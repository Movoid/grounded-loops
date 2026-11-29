"""Internal, local named-files Git storage; not a protocol or semantic gate.

Git reads only a generated configuration, mounted over repository configuration
with bubblewrap. No command invokes a shell, a network helper, hooks, filters,
signing, checkout or automatic maintenance. The parent MUST validate the actual
prepared candidate graph before calling commit_prepared.
"""

from dataclasses import dataclass
from pathlib import Path
import fcntl
import os
import re
import shutil
import stat
import subprocess
import tempfile

from .errors import ProtocolError


def _fail(code, field=None, effects="none"):
    raise ProtocolError(code, field=field, effects=effects)


def canonical_workspace(workspace):
    """Reject aliases, symlinks (including ancestors), and the filesystem root."""
    if not isinstance(workspace, str) or not workspace.startswith("/") or "\0" in workspace:
        _fail("PATH_BOUNDARY", "workspace")
    path = Path(workspace)
    if workspace == "/" or str(path) != workspace or ".." in path.parts:
        _fail("PATH_BOUNDARY", "workspace")
    for parent in (path, *path.parents):
        if parent.is_symlink():
            _fail("PATH_BOUNDARY", "workspace")
    if str(path.resolve()) != workspace:
        _fail("PATH_BOUNDARY", "workspace")
    return path


def member_path(member):
    """Storage path check, not an alternative Ref/schema decoder."""
    if (not isinstance(member, str) or not member or member.startswith("/")
            or any(c in member for c in ("\\", ":", "\0"))
            or any(p in ("", ".", "..", ".git") for p in member.split("/"))):
        _fail("MEMBER_INVALID", "member")
    try:
        member.encode("utf-8", "strict")
    except UnicodeError:
        _fail("MEMBER_INVALID", "member")
    return member


def _branch(branch):
    if (not isinstance(branch, str) or not branch.startswith("refs/heads/")
            or branch.endswith(("/", ".")) or ".." in branch or "@{" in branch
            or any(ord(c) <= 32 or ord(c) == 127 or c in "~^:?*[\\" for c in branch)
            or any(not p or p.startswith(".") or p.endswith(".lock")
                   for p in branch.split("/"))):
        _fail("BASE", "branch")
    try:
        branch.encode("utf-8", "strict")
    except UnicodeError:
        _fail("BASE", "branch")
    return branch


def _oid(value, object_format):
    length = 40 if object_format == "sha1" else 64
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{%d}" % length, value):
        _fail("OBJECT_MISSING", "fullcommit")
    return value


@dataclass(frozen=True)
class _Prepared:
    expected: str | None
    tree: str
    index: Path
    files: tuple


class GitStore:
    """An explicitly owned local repository, with one concrete publication branch.

    Existing repositories with no refs and no own-init format marker cannot be
    identified without reading their configuration: UNSUPPORTED is intentional.
    Native files refs are supported; reftable/linked metadata/alternates are not.
    Concurrent arbitrary mutation of administrative directories is outside this
    filesystem-policy boundary; Git ref and index locks cover cooperating Git.
    """

    def __init__(self, workspace, branch):
        self.path = canonical_workspace(workspace)
        self.workspace = str(self.path)
        self.branch = _branch(branch)
        self.gitdir = self.path / ".git"
        self._prepared = {}

    def _metadata(self):
        if not self.path.is_dir():
            _fail("REPO_BOUNDARY", "workspace")
        canonical_workspace(self.workspace)
        if not self.gitdir.is_dir() or self.gitdir.is_symlink():
            _fail("REPO_BOUNDARY", "gitdir")
        for name in ("commondir", "gitdir", "reftable", "objects/info/alternates",
                     "objects/info/http-alternates", "shallow", "info/grafts"):
            if os.path.lexists(self.gitdir / name):
                _fail("REPO_BOUNDARY", name)
        for name in ("config", "config.worktree", "HEAD", "packed-refs", "index"):
            if (self.gitdir / name).is_symlink():
                _fail("REPO_BOUNDARY", name)
        for name in ("objects", "refs", "logs", "info", "loopstate"):
            root = self.gitdir / name
            if root.is_symlink():
                _fail("REPO_BOUNDARY", name)
            if root.exists():
                for base, dirs, files in os.walk(root, followlinks=False):
                    if any((Path(base) / n).is_symlink() for n in dirs + files):
                        _fail("REPO_BOUNDARY", name)
        if not (self.gitdir / "objects").is_dir() or not (self.gitdir / "refs").is_dir():
            _fail("REPO_BOUNDARY", "gitdir")

    def _read_meta(self, name):
        path = self.gitdir / name
        try:
            if path.is_symlink() or not stat.S_ISREG(path.stat().st_mode):
                _fail("REPO_BOUNDARY", name)
            return path.read_bytes()
        except FileNotFoundError:
            return None
        except OSError:
            _fail("IO_UNAVAILABLE", name)

    def _ref_value(self, branch):
        value = self._read_meta(branch)
        if value is not None:
            try:
                value = value.decode("ascii", "strict").strip()
            except UnicodeError:
                _fail("REPO_BOUNDARY", "branch")
            if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", value):
                _fail("REPO_BOUNDARY", "branch")
            return value
        packed = self._read_meta("packed-refs") or b""
        for line in packed.splitlines():
            if line.startswith((b"#", b"^")):
                continue
            pair = line.split(b" ", 1)
            if len(pair) == 2 and pair[1] == branch.encode("utf-8"):
                try:
                    value = pair[0].decode("ascii", "strict")
                except UnicodeError:
                    _fail("REPO_BOUNDARY", "branch")
                if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", value):
                    _fail("REPO_BOUNDARY", "branch")
                return value
        return None

    def _head(self):
        value = self._read_meta("HEAD")
        if value is None:
            _fail("REPO_BOUNDARY", "HEAD")
        try:
            text = value.decode("utf-8", "strict").strip()
        except UnicodeError:
            _fail("REPO_BOUNDARY", "HEAD")
        if text.startswith("ref: "):
            branch = _branch(text[5:])
            return branch, self._ref_value(branch)
        if re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", text):
            return None, text
        _fail("REPO_BOUNDARY", "HEAD")

    def _format(self, hint=None):
        _, head = self._head()
        known = head or self._ref_value(self.branch)
        if known is not None:
            return "sha1" if len(known) == 40 else "sha256"
        marker = self._read_meta("loopstate/object-format")
        if marker in (b"sha1\n", b"sha256\n"):
            return marker.decode().strip()
        # An exact read can establish object format by verifying that full OID.
        if hint is not None and re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", hint):
            return "sha1" if len(hint) == 40 else "sha256"
        _fail("UNSUPPORTED", "object_format")

    def _run(self, args, *, data=None, index=None, write=False, object_format=None, init=False, prepare_check=None):
        """No narrower Git option disables local includes; bwrap masks that file.

        memfd contains only generated configuration, never existing config bytes.
        The subprocess has no inherited HOME, Git, SSH, credential or trace vars.
        """
        bwrap = shutil.which("bwrap", path="/usr/bin:/bin")
        git = shutil.which("git", path="/usr/bin:/bin")
        if bwrap is None or git is None or not hasattr(os, "memfd_create"):
            _fail("UNSUPPORTED", "git")
        fmt = object_format or self._format()
        version = 0 if fmt == "sha1" else 1
        config = ("[core]\nrepositoryformatversion = %d\nbare = false\n"
                  "logallrefupdates = false\nhooksPath = /dev/null\n"
                  "[gc]\nauto = 0\n[maintenance]\nauto = false\n" % version)
        if fmt == "sha256":
            config += "[extensions]\nobjectFormat = sha256\n"
        fd = os.memfd_create("loopstate-git-config", flags=0)
        try:
            os.write(fd, config.encode("ascii"))
            os.lseek(fd, 0, os.SEEK_SET)
            command = [bwrap, "--ro-bind", "/", "/", "--dev", "/dev", "--unshare-net",
                       "--die-with-parent", "--clearenv"]
            if write:
                command += ["--bind", self.workspace, self.workspace]
            if not init:
                command += ["--ro-bind-data", str(fd), str(self.gitdir / "config")]
                if (self.gitdir / "config.worktree").exists():
                    command += ["--ro-bind-data", str(fd), str(self.gitdir / "config.worktree")]
            env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C",
                   "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_CONFIG_GLOBAL": "/dev/null",
                   "GIT_TERMINAL_PROMPT": "0", "GIT_NO_LAZY_FETCH": "1",
                   "GIT_AUTHOR_NAME": "loopstate", "GIT_AUTHOR_EMAIL": "loopstate@local.invalid",
                   "GIT_COMMITTER_NAME": "loopstate", "GIT_COMMITTER_EMAIL": "loopstate@local.invalid"}
            if index is not None:
                env["GIT_INDEX_FILE"] = str(index)
            for key, value in env.items():
                command += ["--setenv", key, value]
            command += ["--chdir", self.workspace, "--", git, "--no-pager",
                        "--no-optional-locks", "--no-replace-objects", "--literal-pathspecs",
                        "--git-dir=" + str(self.gitdir), "--work-tree=" + self.workspace]
            command += args
            options = dict(stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           env={"PATH": "/usr/bin:/bin"}, pass_fds=(fd,))
            if prepare_check is None:
                return subprocess.run(command, input=data, check=False, **options)
            # Native update-ref prepare locks the branch and its checked-out
            # HEAD. Explicit symref-verify in the same transaction is rejected
            # by Git as a duplicate implicit HEAD update. Inspect the real HEAD
            # after prepare, while those native locks remain held, then commit.
            process = subprocess.Popen(command, stdin=subprocess.PIPE, **options)
            try:
                process.stdin.write(data)
                process.stdin.flush()
                started = process.stdout.readline()
                prepared = process.stdout.readline()
                prefix = started + prepared
                if prepared != b"prepare: ok\n":
                    process.stdin.close()
                    process.stdin = None
                    out, err = process.communicate()
                    return subprocess.CompletedProcess(command, process.returncode, prefix + out, err)
                try:
                    prepare_check()
                except BaseException:
                    process.stdin.write(b"abort\n")
                    process.stdin.close()
                    process.stdin = None
                    process.communicate()
                    raise
                process.stdin.write(b"commit\n")
                process.stdin.close()
                process.stdin = None
                out, err = process.communicate()
                return subprocess.CompletedProcess(command, process.returncode, prefix + out, err)
            finally:
                if process.poll() is None:
                    if process.stdin is not None:
                        process.stdin.close()
                    process.stdin = None
                    process.communicate()
        except (OSError, KeyboardInterrupt):
            uncertain_ref = write and args[0] == "update-ref"
            _fail("RECEIPT_UNKNOWN" if uncertain_ref else "IO_UNAVAILABLE", "git",
                  "unknown" if uncertain_ref else ("partial" if write else "none"))
        finally:
            os.close(fd)

    def _git(self, args, **kwargs):
        result = self._run(args, **kwargs)
        if result.returncode:
            _fail("IO_UNAVAILABLE", "git", "partial" if kwargs.get("write") else "none")
        return result.stdout

    @classmethod
    def create(cls, workspace, branch="refs/heads/state"):
        path = canonical_workspace(workspace)
        if os.path.lexists(path):
            _fail("EXISTS", "workspace")
        try:
            path.mkdir()
        except OSError:
            _fail("IO_UNAVAILABLE", "workspace")
        try:
            return cls.init(workspace, branch)
        except ProtocolError as exc:
            raise ProtocolError(exc.code, field=exc.field, effects="partial") from exc

    @classmethod
    def init(cls, workspace, branch="refs/heads/state"):
        store = cls(workspace, branch)
        if not store.path.is_dir():
            _fail("PATH_BOUNDARY", "workspace")
        if os.path.lexists(store.gitdir):
            store.inspect()
            return store
        try:
            if any(store.path.iterdir()):
                _fail("NOT_EMPTY", "workspace")
        except OSError:
            _fail("IO_UNAVAILABLE", "workspace")
        try:
            store._git(["init", "--template=", "--object-format=sha1", "--ref-format=files",
                        "--initial-branch=" + branch[len("refs/heads/"):]],
                       write=True, object_format="sha1", init=True)
            runtime = store.gitdir / "loopstate"
            runtime.mkdir()
            (runtime / "object-format").write_bytes(b"sha1\n")
        except OSError:
            _fail("IO_UNAVAILABLE", "workspace", "partial")
        store.inspect()
        return store

    def commit_bytes(self, commit):
        self._metadata()
        fmt = self._format(commit)
        _oid(commit, fmt)
        kind = self._run(["cat-file", "-t", commit], object_format=fmt)
        if kind.returncode or kind.stdout != b"commit\n":
            _fail("OBJECT_MISSING", "fullcommit")
        result = self._run(["cat-file", "commit", commit], object_format=fmt)
        if result.returncode:
            _fail("OBJECT_MISSING", "fullcommit")
        return result.stdout

    def parents(self, commit):
        header = self.commit_bytes(commit).split(b"\n\n", 1)[0]
        try:
            parents = [line[7:].decode("ascii", "strict") for line in header.splitlines()
                       if line.startswith(b"parent ")]
        except UnicodeError:
            _fail("OBJECT_MISSING", "parent")
        for parent in parents:
            _oid(parent, self._format(commit))
        return parents

    def tree(self, commit):
        self.commit_bytes(commit)
        raw = self._git(["ls-tree", "-r", "-t", "-z", "--full-tree", commit],
                        object_format=self._format(commit))
        entries = {}
        directories = []
        for row in raw.split(b"\0"):
            if not row:
                continue
            try:
                meta, path = row.split(b"\t", 1)
                mode, kind, oid = meta.decode("ascii").split(" ")
                name = path.decode("utf-8", "strict")
            except (ValueError, UnicodeError):
                _fail("MEMBER_INVALID", "member")
            member_path(name)
            if mode == "040000" and kind == "tree":
                directories.append(name)
                continue
            if mode not in ("100644", "100755") or kind != "blob":
                _fail("MEMBER_INVALID", name)
            entries[name] = (mode, oid)
        if any(not any(p.startswith(d + "/") for p in entries) for d in directories):
            _fail("MEMBER_INVALID", "empty_tree")
        return entries

    def _member_entry(self, commit, member, *, missing=False):
        """Select one blob path without enumerating sibling contents."""
        member_path(member)
        self.commit_bytes(commit)
        tree = commit
        fmt = self._format(commit)
        parts = member.split("/")
        for number, part in enumerate(parts):
            raw = self._git(["ls-tree", "-z", tree, "--", part], object_format=fmt)
            rows = [r for r in raw.split(b"\0") if r]
            if not rows and missing:
                return None
            if len(rows) != 1:
                _fail("OBJECT_MISSING", "member")
            meta, name = rows[0].split(b"\t", 1)
            mode, kind, oid = meta.decode("ascii").split(" ")
            if name != part.encode():
                _fail("MEMBER_INVALID", "member")
            if number < len(parts) - 1:
                if mode != "040000" or kind != "tree":
                    _fail("MEMBER_INVALID", "member")
                tree = oid
            else:
                if mode not in ("100644", "100755") or kind != "blob":
                    _fail("MEMBER_INVALID", "member")
                return mode, oid

    def read_member(self, commit, member):
        """Read only selected path components, without scanning sibling content."""
        _, oid = self._member_entry(commit, member)
        return self._git(["cat-file", "blob", oid], object_format=self._format(commit))

    def diff(self, from_commit, to_commit, members):
        """Binary-safe native diff of ONLY explicit literal file members.

        No revision expressions, implicit HEAD, directory/prefix expansion,
        rename discovery, textconv, external diff driver or output side effect.
        The parent owns export destination collision/digest handling.
        """
        if type(members) is not list or not members:
            _fail("SHAPE", "members")
        for member in members:
            member_path(member)
        if len(set(members)) != len(members):
            _fail("SHAPE", "members")
        self.commit_bytes(from_commit)
        self.commit_bytes(to_commit)
        for member in members:
            before = self._member_entry(from_commit, member, missing=True)
            after = self._member_entry(to_commit, member, missing=True)
            if before is None and after is None:
                _fail("OBJECT_MISSING", "member")
        return self._git(["diff", "--binary", "--full-index", "--no-renames",
                          "--no-ext-diff", "--no-textconv", "--no-color", "--no-relative",
                          "--src-prefix=a/", "--dst-prefix=b/", from_commit, to_commit,
                          "--", *members], object_format=self._format(from_commit))

    def _index_entries(self, index=None):
        raw = self._git(["ls-files", "--stage", "-z"], index=index)
        entries = {}
        for row in raw.split(b"\0"):
            if not row:
                continue
            meta, path = row.split(b"\t", 1)
            mode, oid, stage = meta.decode("ascii").split(" ")
            if stage != "0":
                _fail("INDEX_CONFLICT", "index")
            try:
                member = path.decode("utf-8", "strict")
            except UnicodeError:
                _fail("MEMBER_INVALID", "index")
            member_path(member)
            entries[member] = (mode, oid)
        return entries

    def _precondition(self, expected_head, *, index_lock=False):
        self._metadata()
        head_ref, head = self._head()
        if head_ref != self.branch or head != expected_head:
            _fail("HEAD_CHANGED", "expected_head")
        if expected_head is not None:
            _oid(expected_head, self._format())
        if not index_lock and os.path.lexists(self.gitdir / "index.lock"):
            _fail("INDEX_CONFLICT", "index")
        expected = {} if head is None else self.tree(head)
        if self._index_entries() != expected:
            _fail("INDEX_CONFLICT", "index")
        return expected

    def inspect(self):
        """Catalog Data fixed keys; unused query fields are null/empty.

        dirty_members includes tracked/index and non-ignored untracked paths;
        ignored paths are not a cleanliness/coverage guarantee. No state parsing.
        """
        unused = {"refs": [], "counts": [], "direct": None, "artifact": None, "artifact_sha256": None}
        if self.path.exists() and not self.path.is_dir():
            _fail("PATH_BOUNDARY", "workspace")
        if not self.path.exists() or not os.path.lexists(self.gitdir):
            return {"workspace": self.workspace, "repository": "absent", "gitdir": None,
                    "common_dir": None, "object_dir": None, "object_format": None,
                    "head_ref": None, "head": None, "local_metadata": None, "dirty_members": [], **unused}
        self._metadata()
        branch, head = self._head()
        fmt = self._format()
        if head is not None:
            self.commit_bytes(head)
        raw = self._git(["diff-files", "--name-only", "-z", "--no-ext-diff",
                         "--no-textconv", "--ignore-submodules=all"])
        def names(raw_names):
            result = set()
            for raw_name in raw_names.split(b"\0"):
                if not raw_name:
                    continue
                try:
                    # Git reports an untracked nested repository as a directory
                    # with trailing slash. Data Members never have empty parts.
                    name = raw_name.decode("utf-8", "strict").removesuffix("/")
                except UnicodeError:
                    _fail("MEMBER_INVALID", "dirty_members")
                result.add(member_path(name))
            return result
        dirty = names(raw)
        staged = self._index_entries()
        expected = {} if head is None else self.tree(head)
        dirty.update(p for p in staged.keys() | expected.keys() if staged.get(p) != expected.get(p))
        untracked = self._git(["ls-files", "--others", "--exclude-standard", "-z"])
        dirty.update(names(untracked))
        return {"workspace": self.workspace, "repository": "unborn" if head is None else "ready",
                "gitdir": str(self.gitdir), "common_dir": str(self.gitdir),
                "object_dir": str(self.gitdir / "objects"), "object_format": fmt,
                "head_ref": branch, "head": head, "local_metadata": True,
                "dirty_members": sorted(dirty), **unused}

    def _runtime(self):
        root = self.gitdir / "loopstate"
        root.mkdir(exist_ok=True)
        return root

    def _writer_lock(self):
        try:
            fd = os.open(self._runtime() / "writer.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        except OSError:
            _fail("IO_UNAVAILABLE", "writer", "partial")
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            os.close(fd)
            _fail("INDEX_CONFLICT", "writer")
        return fd

    def prepare(self, expected_head, files, invocation, seq, request_hash, *, modes=None):
        if (not isinstance(invocation, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", invocation)
                or type(seq) is not int or seq < 1 or not isinstance(request_hash, str)
                or not re.fullmatch(r"[0-9a-f]{64}", request_hash) or type(files) is not dict
                or not files or any(type(data) is not bytes for data in files.values())):
            _fail("SHAPE")
        for member in files:
            member_path(member)
        modes = {} if modes is None else modes
        if (type(modes) is not dict or any(p not in files for p in modes)
                or any(mode not in ("100644", "100755") for mode in modes.values())):
            _fail("SHAPE", "modes")
        operation = "state/operations/%d.json" % seq
        if "state/index.json" not in files or operation not in files:
            _fail("JOIN", "files")
        self._metadata()
        self._precondition(expected_head)
        lock = self._writer_lock()
        effects = "partial"
        try:
            old = self._precondition(expected_head)
            if any(p in old and p != "state/index.json" for p in files):
                _fail("CONTENT_CONFLICT", "files")
            for name in files:
                target = self.path / name
                for part in (target, *target.parents):
                    if part == self.path:
                        break
                    if part.is_symlink():
                        _fail("PATH_BOUNDARY", name)
                    if part.is_dir() and os.path.lexists(part / ".git"):
                        _fail("REPO_BOUNDARY", name)
                if target.exists() and not target.is_file():
                    _fail("MEMBER_INVALID", name)
            runtime = Path(tempfile.mkdtemp(prefix="candidate-", dir=self._runtime()))
            index = runtime / "index"
            effects = "partial"
            self._git(["read-tree", "--empty"] if expected_head is None else ["read-tree", expected_head],
                      index=index, write=True)
            entries = []
            for name, data in files.items():
                oid = self._git(["hash-object", "-w", "--stdin", "--no-filters"],
                                data=data, write=True).decode().strip()
                # Never import dirty working-tree mode bits into the candidate.
                mode = modes.get(name, old.get(name, ("100644", None))[0])
                entries.append((name, mode, oid))
            stream = b"".join((mode + " " + oid + "\t" + name).encode() + b"\0"
                              for name, mode, oid in entries)
            self._git(["update-index", "-z", "--index-info"], data=stream, index=index, write=True)
            tree = self._git(["write-tree"], index=index, write=True).decode().strip()
            message = ("loopstate %s %d %s\n" % (invocation, seq, request_hash)).encode("ascii")
            args = ["commit-tree", "--no-gpg-sign", tree]
            if expected_head is not None:
                args += ["-p", expected_head]
            candidate = self._git(args, data=message, write=True).decode().strip()
            prepared = _Prepared(expected_head, tree, index, tuple(entries))
            self._verify_candidate(candidate, prepared)
            self._prepared[candidate] = prepared
            return candidate
        except ProtocolError as exc:
            if effects != "none" and exc.effects == "none":
                raise ProtocolError(exc.code, field=exc.field, effects=effects) from exc
            raise
        except OSError:
            _fail("IO_UNAVAILABLE", "candidate", effects)
        finally:
            os.close(lock)

    def _verify_candidate(self, candidate, prepared):
        parents = self.parents(candidate)
        if parents != ([] if prepared.expected is None else [prepared.expected]):
            _fail("BASE", "candidate", "partial")
        raw = self.commit_bytes(candidate)
        if raw.split(b"\n", 1)[0] != ("tree " + prepared.tree).encode():
            _fail("BASE", "candidate", "partial")
        before = {} if prepared.expected is None else self.tree(prepared.expected)
        after = self.tree(candidate)
        expected = dict(before)
        expected.update({name: (mode, oid) for name, mode, oid in prepared.files})
        if after != expected:
            _fail("JOIN", "candidate", "partial")
        if self._index_entries(prepared.index) != after:
            _fail("INDEX_CONFLICT", "candidate", "partial")

    def describe_commit(self, fullcommit):
        """Actual parents and exact tree changes, no textconv/diff interpretation.

        For a merge, changed compares its first parent; the complete parents
        list lets the owning graph checker reject unsupported multi-parent cuts.
        An unborn/root commit compares the empty tree. Paths are decoded strict
        UTF-8 and validated as protocol Members; arbitrary binary filenames fail
        MEMBER_INVALID rather than being quoted, split at newlines or coerced.
        """
        parents = self.parents(fullcommit)
        before = self.tree(parents[0]) if parents else {}
        after = self.tree(fullcommit)
        changed = []
        for member in sorted(before.keys() | after.keys()):
            old = before.get(member, (None, None))
            new = after.get(member, (None, None))
            if old != new:
                changed.append({"member": member, "old_mode": old[0], "old_oid": old[1],
                                "new_mode": new[0], "new_oid": new[1]})
        return {"parents": parents, "changed": changed}

    def commit_prepared(self, expected_head, candidate):
        prepared = self._prepared.get(candidate)
        if prepared is None or prepared.expected != expected_head:
            _fail("BASE", "candidate")
        try:
            self._metadata()
            lock = self._writer_lock()
        except ProtocolError as exc:
            raise ProtocolError(exc.code, field=exc.field,
                                    effects="partial" if exc.effects == "none" else exc.effects) from exc
        index_lock = self.gitdir / "index.lock"
        index_fd = None
        owns_index_lock = False
        updated = False
        uncertain = False
        try:
            self._precondition(expected_head)
            self._verify_candidate(candidate, prepared)
            try:
                index_fd = os.open(index_lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
                owns_index_lock = True
            except FileExistsError:
                _fail("INDEX_CONFLICT", "index", "partial")
            self._precondition(expected_head, index_lock=True)
            data = prepared.index.read_bytes()
            with os.fdopen(index_fd, "wb") as out:
                index_fd = None
                out.write(data)
                out.flush()
                os.fsync(out.fileno())
            old = expected_head or "0" * (40 if self._format() == "sha1" else 64)
            transaction = ("start\noption no-deref\nupdate %s %s %s\nprepare\n"
                           % (self.branch, candidate, old)).encode("utf-8")
            def prepared_check():
                self._precondition(expected_head, index_lock=True)
                if not (self.gitdir / "HEAD.lock").is_file():
                    _fail("HEAD_CHANGED", "head_ref", "partial")
            result = self._run(["update-ref", "--stdin"], data=transaction, write=True,
                               prepare_check=prepared_check)
            if result.returncode:
                # Inspect actual branch: nonzero is NOT itself proof of no publication.
                observed = self._ref_value(self.branch)
                if observed == candidate:
                    updated = True
                    _fail("RECEIPT_UNKNOWN", "candidate", "unknown")
                if observed != expected_head:
                    _fail("HEAD_CHANGED", "expected_head", "partial")
                _fail("IO_UNAVAILABLE", "git", "partial")
            updated = True
            os.replace(index_lock, self.gitdir / "index")
            if self._ref_value(self.branch) != candidate:
                _fail("RECEIPT_UNKNOWN", "candidate", "unknown")
            del self._prepared[candidate]
            return candidate
        except ProtocolError as exc:
            if updated or exc.effects == "unknown":
                uncertain = True
                raise ProtocolError(exc.code, field=exc.field, effects="unknown") from exc
            if exc.effects == "none":
                raise ProtocolError(exc.code, field=exc.field, effects="partial") from exc
            raise
        except OSError as exc:
            raise ProtocolError("RECEIPT_UNKNOWN" if updated else "IO_UNAVAILABLE",
                                field="index", effects="unknown" if updated else "partial") from exc
        finally:
            try:
                if index_fd is not None:
                    os.close(index_fd)
                # Only archive OUR known-unpublished lock. If archiving fails,
                # leave it in place and preserve the original partial failure;
                # never unblock a writer by deleting somebody else's staging.
                if owns_index_lock and not updated and not uncertain and index_lock.exists():
                    try:
                        os.replace(index_lock, prepared.index.parent / "unpublished-index.lock")
                    except OSError:
                        pass
            finally:
                os.close(lock)

    def publish(self, expected_head, files, invocation, seq, request_hash, *, modes=None):
        """Internal convenience only; parent graph validation uses the split API."""
        candidate = self.prepare(expected_head, files, invocation, seq, request_hash, modes=modes)
        return self.commit_prepared(expected_head, candidate)
