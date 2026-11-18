"""
Virtual Linux Environment Engine for OS Odyssey.

Provides a safe, deterministic, in-memory virtualized Linux environment:
- In-memory Virtual File System (VFS) with standard Linux root tree (/bin, /etc, /proc, /home/student, /tmp, /var).
- Stateful shell sessions with CWD, environment variables, command history.
- Parser supporting piping (|), output redirection (>, >>), command chaining (;, &&).
- Implements core OS utilities:
  File/Dir: ls, cd, pwd, mkdir, rmdir, touch, cp, mv, rm, cat, head, tail, wc, grep, find, chmod, chown
  System/Proc: ps, top, free, lscpu, uptime, df, du, uname, whoami, kill, sleep
  Shell/Env: echo, env, export, history, clear, help
- Synthetic /proc filesystem: /proc/cpuinfo, /proc/meminfo, /proc/version, /proc/uptime, /proc/self/fd
"""

from __future__ import annotations

import datetime
import os
import re
import shlex
import time
from typing import Any, Dict, List, Optional, Tuple


class VNode:
    """Virtual Inode representing a file or directory in VFS."""

    def __init__(
        self,
        name: str,
        is_dir: bool = False,
        content: str = "",
        mode: str = "rw-r--r--",
        owner: str = "student",
        group: str = "student",
    ):
        self.name = name
        self.is_dir = is_dir
        self.content = content
        self.children: Dict[str, VNode] = {} if is_dir else {}
        self.mode = ("d" if is_dir else "-") + mode
        self.owner = owner
        self.group = group
        self.mtime = datetime.datetime.now()
        self.size = len(content.encode("utf-8")) if not is_dir else 4096

    def touch(self):
        self.mtime = datetime.datetime.now()

    def set_content(self, text: str):
        self.content = text
        self.size = len(text.encode("utf-8"))
        self.touch()


class VirtualLinuxSession:
    """Stateful Linux shell session for an individual student."""

    def __init__(self, session_id: str):
        self.session_id = session_id
        self.env: Dict[str, str] = {
            "USER": "student",
            "HOME": "/home/student",
            "SHELL": "/bin/bash",
            "PWD": "/home/student",
            "TERM": "xterm-256color",
            "PATH": "/usr/local/bin:/usr/bin:/bin",
            "LANG": "en_US.UTF-8",
        }
        self.history: List[str] = []
        self.created_at = time.time()
        self.cwd = "/home/student"
        self.root = self._init_vfs()

    def _init_vfs(self) -> VNode:
        root = VNode("", is_dir=True, mode="rwxr-xr-x", owner="root", group="root")

        # Directories
        for d in ["bin", "etc", "home", "home/student", "proc", "tmp", "var", "var/log", "usr", "usr/bin"]:
            self._mkdir_p(root, d)

        # /etc files
        self._write_file(
            root,
            "etc/os-release",
            'NAME="OS Odyssey GNU/Linux"\nVERSION="2026.1 LTS"\nID=os-odyssey\nPRETTY_NAME="OS Odyssey Academic Sandbox 2.0"\n',
        )
        self._write_file(root, "etc/hostname", "os-odyssey-node01\n")
        self._write_file(
            root,
            "etc/passwd",
            "root:x:0:0:root:/root:/bin/bash\nstudent:x:1000:1000:Student User:/home/student:/bin/bash\ndaemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin\n",
        )

        # /home/student files
        student_files = {
            "home/student/notes.txt": (
                "OS ODYSSEY - REVISION NOTES\n"
                "---------------------------\n"
                "1. CPU Scheduling: Preemptive (SRTF, RR) vs Non-Preemptive (FCFS, SJF)\n"
                "2. Synchronization: Mutual Exclusion, Progress, Bounded Waiting\n"
                "3. Deadlocks: 4 Coffman conditions; Banker's algorithm safe sequence\n"
                "4. Virtual Memory: EAT = (1-p)*ma + p*PFT; Belady's anomaly in FIFO\n"
            ),
            "home/student/hello.c": (
                '#include <stdio.h>\n#include <unistd.h>\n\nint main() {\n    printf("Hello from OS Odyssey PID=%d\\n", getpid());\n    return 0;\n}\n'
            ),
            "home/student/grades.csv": (
                "StudentID,Course,Score,Grade\n"
                "CS201,Operating Systems,94,A\n"
                "CS202,Computer Networks,88,B\n"
                "CS203,Database Systems,91,A\n"
                "CS204,Compiler Design,85,B\n"
            ),
            "home/student/.bashrc": (
                "# ~/.bashrc: executed by bash for non-login shells.\n"
                "export PS1='\\u@\\h:\\w\\$ '\nalias ll='ls -la'\nalias grep='grep --color=auto'\n"
            ),
        }
        for path, content in student_files.items():
            self._write_file(root, path, content, owner="student")

        return root

    def _mkdir_p(self, root: VNode, path: str):
        curr = root
        parts = [p for p in path.strip("/").split("/") if p]
        for part in parts:
            if part not in curr.children:
                curr.children[part] = VNode(part, is_dir=True, mode="rwxr-xr-x", owner="student")
            curr = curr.children[part]

    def _write_file(self, root: VNode, path: str, content: str, owner: str = "root"):
        parts = [p for p in path.strip("/").split("/") if p]
        curr = root
        for part in parts[:-1]:
            if part not in curr.children:
                curr.children[part] = VNode(part, is_dir=True, mode="rwxr-xr-x", owner=owner)
            curr = curr.children[part]
        filename = parts[-1]
        node = VNode(filename, is_dir=False, content=content, mode="rw-r--r--", owner=owner)
        curr.children[filename] = node

    def _resolve_path(self, path: str) -> str:
        """Resolve relative or absolute path into normalized absolute path."""
        if path.startswith("/"):
            target = path
        elif path.startswith("~"):
            target = self.env["HOME"] + path[1:]
        else:
            target = os.path.join(self.cwd, path).replace("\\", "/")

        # Normalize . and ..
        parts: List[str] = []
        for p in target.split("/"):
            if not p or p == ".":
                continue
            if p == "..":
                if parts:
                    parts.pop()
            else:
                parts.append(p)
        return "/" + "/".join(parts)

    def _get_node(self, abs_path: str) -> Optional[VNode]:
        """Look up VNode at normalized absolute path."""
        if abs_path == "/" or not abs_path:
            return self.root

        # Handle dynamic /proc entries
        if abs_path.startswith("/proc"):
            return self._generate_proc_node(abs_path)

        parts = [p for p in abs_path.strip("/").split("/") if p]
        curr = self.root
        for part in parts:
            if not curr.is_dir or part not in curr.children:
                return None
            curr = curr.children[part]
        return curr

    def _generate_proc_node(self, path: str) -> Optional[VNode]:
        """Synthesize dynamic Linux /proc files."""
        uptime_sec = int(time.time() - self.created_at) + 12480
        if path == "/proc" or path == "/proc/":
            n = VNode("proc", is_dir=True, mode="r-xr-xr-x", owner="root")
            for sub in ["cpuinfo", "meminfo", "version", "uptime", "self"]:
                n.children[sub] = VNode(sub, is_dir=(sub == "self"))
            return n

        if path == "/proc/meminfo":
            c = (
                "MemTotal:        8192000 kB\n"
                "MemFree:         4321456 kB\n"
                "MemAvailable:    6245890 kB\n"
                "Buffers:          248102 kB\n"
                "Cached:          2154388 kB\n"
                "SwapCached:            0 kB\n"
                "Active:          2104500 kB\n"
                "Inactive:        1250320 kB\n"
                "SwapTotal:       2097148 kB\n"
                "SwapFree:        2097148 kB\n"
                "Dirty:                48 kB\n"
                "Writeback:             0 kB\n"
            )
            return VNode("meminfo", is_dir=False, content=c)

        if path == "/proc/cpuinfo":
            c = (
                "processor\t: 0\n"
                "vendor_id\t: GenuineIntel\n"
                "cpu family\t: 6\n"
                "model name\t: OS Odyssey Virtual CPU v2.4 (x86_64)\n"
                "cpu MHz\t\t: 3200.000\n"
                "cache size\t: 16384 KB\n"
                "cpu cores\t: 4\n"
                "flags\t\t: fpu vme de pse tsc msr pae mce cx8 apic sep mtrr pge mca cmov pat pse36 clflush mmx fxsr sse sse2 ss ht syscall nx lm constant_tsc\n\n"
                "processor\t: 1\n"
                "vendor_id\t: GenuineIntel\n"
                "cpu family\t: 6\n"
                "model name\t: OS Odyssey Virtual CPU v2.4 (x86_64)\n"
                "cpu MHz\t\t: 3200.000\n"
                "cache size\t: 16384 KB\n"
                "cpu cores\t: 4\n"
            )
            return VNode("cpuinfo", is_dir=False, content=c)

        if path == "/proc/version":
            c = "Linux version 6.5.0-generic (buildd@os-odyssey) (gcc 13.2.0) #42-Ubuntu SMP PREEMPT_DYNAMIC\n"
            return VNode("version", is_dir=False, content=c)

        if path == "/proc/uptime":
            c = f"{uptime_sec}.42 {uptime_sec * 3}.18\n"
            return VNode("uptime", is_dir=False, content=c)

        if path in ["/proc/self", "/proc/self/fd"]:
            n = VNode("fd", is_dir=True)
            n.children["0"] = VNode("0 -> /dev/pts/0")
            n.children["1"] = VNode("1 -> /dev/pts/0")
            n.children["2"] = VNode("2 -> /dev/pts/0")
            return n

        return None

    def execute_command_line(self, command_line: str) -> Dict[str, Any]:
        """Execute a full shell command line with support for pipes, redirection, and chaining."""
        trimmed = command_line.strip()
        if not trimmed:
            return {"stdout": "", "stderr": "", "exit_code": 0, "cwd": self.cwd}

        self.history.append(trimmed)

        # Support chaining: && and ;
        if ";" in trimmed:
            subcmds = [s.strip() for s in trimmed.split(";") if s.strip()]
            all_stdout = ""
            all_stderr = ""
            code = 0
            for sc in subcmds:
                res = self.execute_command_line(sc)
                all_stdout += res["stdout"]
                all_stderr += res["stderr"]
                code = res["exit_code"]
            return {"stdout": all_stdout, "stderr": all_stderr, "exit_code": code, "cwd": self.cwd}

        if "&&" in trimmed:
            subcmds = [s.strip() for s in trimmed.split("&&") if s.strip()]
            all_stdout = ""
            all_stderr = ""
            code = 0
            for sc in subcmds:
                res = self.execute_command_line(sc)
                all_stdout += res["stdout"]
                all_stderr += res["stderr"]
                code = res["exit_code"]
                if code != 0:
                    break
            return {"stdout": all_stdout, "stderr": all_stderr, "exit_code": code, "cwd": self.cwd}

        # Support pipeline: cmd1 | cmd2 | cmd3
        if "|" in trimmed:
            pipe_stages = [p.strip() for p in trimmed.split("|")]
            pipeline_input = ""
            code = 0
            stderr_acc = ""
            for stage in pipe_stages:
                res = self._execute_single_stage(stage, stdin_data=pipeline_input)
                pipeline_input = res["stdout"]
                if res["stderr"]:
                    stderr_acc += res["stderr"]
                code = res["exit_code"]
                if code != 0:
                    break
            return {"stdout": pipeline_input, "stderr": stderr_acc, "exit_code": code, "cwd": self.cwd}

        return self._execute_single_stage(trimmed, stdin_data="")

    def _execute_single_stage(self, stage: str, stdin_data: str) -> Dict[str, Any]:
        """Execute a single command with redirection handling."""
        # Handle output redirection: > or >>
        append_mode = False
        redirect_file = None

        if ">>" in stage:
            parts = stage.split(">>", 1)
            stage = parts[0].strip()
            redirect_file = parts[1].strip()
            append_mode = True
        elif ">" in stage:
            parts = stage.split(">", 1)
            stage = parts[0].strip()
            redirect_file = parts[1].strip()
            append_mode = False

        # Environment variable expansion
        expanded = self._expand_vars(stage)

        try:
            tokens = shlex.split(expanded)
        except Exception as e:
            return {"stdout": "", "stderr": f"bash: syntax error: {e}\n", "exit_code": 2, "cwd": self.cwd}

        if not tokens:
            return {"stdout": "", "stderr": "", "exit_code": 0, "cwd": self.cwd}

        cmd = tokens[0]
        args = tokens[1:]

        stdout, stderr, exit_code = self._dispatch(cmd, args, stdin_data)

        # Write redirection if requested
        if redirect_file and exit_code == 0:
            target_path = self._resolve_path(redirect_file)
            parent_path = "/" + "/".join([p for p in target_path.strip("/").split("/")[:-1] if p])
            if not parent_path:
                parent_path = "/"
            parent = self._get_node(parent_path)
            if not parent or not parent.is_dir:
                return {
                    "stdout": "",
                    "stderr": f"bash: {redirect_file}: No such file or directory\n",
                    "exit_code": 1,
                    "cwd": self.cwd,
                }
            fname = target_path.split("/")[-1]
            existing = parent.children.get(fname)
            if existing and append_mode:
                existing.set_content(existing.content + stdout)
            elif existing:
                existing.set_content(stdout)
            else:
                parent.children[fname] = VNode(fname, is_dir=False, content=stdout, owner="student")
            stdout = ""

        return {"stdout": stdout, "stderr": stderr, "exit_code": exit_code, "cwd": self.cwd}

    def _expand_vars(self, s: str) -> str:
        for k, v in self.env.items():
            s = s.replace(f"${k}", v)
            s = s.replace(f"${{{k}}}", v)
        return s

    def _dispatch(self, cmd: str, args: List[str], stdin: str) -> Tuple[str, str, int]:
        """Dispatch built-in Linux commands."""
        # 1. PWD
        if cmd == "pwd":
            return f"{self.cwd}\n", "", 0

        # 2. CD
        if cmd == "cd":
            target = args[0] if args else self.env["HOME"]
            resolved = self._resolve_path(target)
            node = self._get_node(resolved)
            if not node:
                return "", f"bash: cd: {target}: No such file or directory\n", 1
            if not node.is_dir:
                return "", f"bash: cd: {target}: Not a directory\n", 1
            self.cwd = resolved
            self.env["PWD"] = resolved
            return "", "", 0

        # 3. LS
        if cmd == "ls":
            show_all = any(a in ["-a", "-la", "-al"] for a in args)
            long_format = any(a in ["-l", "-la", "-al", "-lh"] for a in args)
            targets = [a for a in args if not a.startswith("-")]
            target_path = self._resolve_path(targets[0]) if targets else self.cwd
            node = self._get_node(target_path)
            if not node:
                return "", f"ls: cannot access '{targets[0]}': No such file or directory\n", 2

            if not node.is_dir:
                # single file
                if long_format:
                    return f"{node.mode} 1 {node.owner} {node.group} {node.size:>6} {node.mtime.strftime('%b %d %H:%M')} {node.name}\n", "", 0
                return f"{node.name}\n", "", 0

            entries = list(node.children.keys())
            if show_all:
                entries = [".", ".."] + entries
            else:
                entries = [e for e in entries if not e.startswith(".")]
            entries.sort()

            if long_format:
                lines = [f"total {len(entries) * 4}"]
                for e in entries:
                    if e == ".":
                        m, s, o, g = node.mode, 4096, node.owner, node.group
                    elif e == "..":
                        m, s, o, g = "drwxr-xr-x", 4096, "root", "root"
                    else:
                        child = node.children[e]
                        m, s, o, g = child.mode, child.size, child.owner, child.group
                    dt_str = node.mtime.strftime("%b %d %H:%M")
                    lines.append(f"{m} 1 {o} {g} {s:>6} {dt_str} {e}")
                return "\n".join(lines) + "\n", "", 0

            return "  ".join(entries) + ("\n" if entries else ""), "", 0

        # 4. CAT
        if cmd == "cat":
            if not args and stdin:
                return stdin, "", 0
            if not args:
                return "", "", 0
            out = ""
            for a in args:
                p = self._resolve_path(a)
                node = self._get_node(p)
                if not node:
                    return "", f"cat: {a}: No such file or directory\n", 1
                if node.is_dir:
                    return "", f"cat: {a}: Is a directory\n", 1
                out += node.content
            return out, "", 0

        # 5. ECHO
        if cmd == "echo":
            text = " ".join(args)
            # Remove enclosing quotes if present
            if (text.startswith('"') and text.endswith('"')) or (text.startswith("'") and text.endswith("'")):
                text = text[1:-1]
            return f"{text}\n", "", 0

        # 6. MKDIR
        if cmd == "mkdir":
            if not args:
                return "", "mkdir: missing operand\n", 1
            targets = [a for a in args if not a.startswith("-")]
            for t in targets:
                p = self._resolve_path(t)
                parent_p = "/" + "/".join([x for x in p.strip("/").split("/")[:-1] if x])
                parent = self._get_node(parent_p or "/")
                if not parent or not parent.is_dir:
                    return "", f"mkdir: cannot create directory '{t}': No such file or directory\n", 1
                fname = p.split("/")[-1]
                if fname in parent.children:
                    return "", f"mkdir: cannot create directory '{t}': File exists\n", 1
                parent.children[fname] = VNode(fname, is_dir=True, owner="student")
            return "", "", 0

        # 7. TOUCH
        if cmd == "touch":
            if not args:
                return "", "touch: missing file operand\n", 1
            for t in args:
                p = self._resolve_path(t)
                existing = self._get_node(p)
                if existing:
                    existing.touch()
                else:
                    parent_p = "/" + "/".join([x for x in p.strip("/").split("/")[:-1] if x])
                    parent = self._get_node(parent_p or "/")
                    if not parent or not parent.is_dir:
                        return "", f"touch: cannot touch '{t}': No such file or directory\n", 1
                    fname = p.split("/")[-1]
                    parent.children[fname] = VNode(fname, is_dir=False, content="", owner="student")
            return "", "", 0

        # 8. RM
        if cmd == "rm":
            recursive = any(a in ["-r", "-rf", "-R"] for a in args)
            targets = [a for a in args if not a.startswith("-")]
            if not targets:
                return "", "rm: missing operand\n", 1
            for t in targets:
                p = self._resolve_path(t)
                if p in ["/", "/bin", "/etc", "/home", "/proc"]:
                    return "", f"rm: it is dangerous to operate recursively on '{t}'\n", 1
                parent_p = "/" + "/".join([x for x in p.strip("/").split("/")[:-1] if x])
                parent = self._get_node(parent_p or "/")
                fname = p.split("/")[-1]
                if not parent or fname not in parent.children:
                    return "", f"rm: cannot remove '{t}': No such file or directory\n", 1
                node = parent.children[fname]
                if node.is_dir and not recursive:
                    return "", f"rm: cannot remove '{t}': Is a directory\n", 1
                del parent.children[fname]
            return "", "", 0

        # 9. CP
        if cmd == "cp":
            if len(args) < 2:
                return "", "cp: missing file operand\n", 1
            src_p = self._resolve_path(args[0])
            dest_p = self._resolve_path(args[1])
            src_node = self._get_node(src_p)
            if not src_node:
                return "", f"cp: cannot stat '{args[0]}': No such file or directory\n", 1
            dest_parent_p = "/" + "/".join([x for x in dest_p.strip("/").split("/")[:-1] if x])
            dest_parent = self._get_node(dest_parent_p or "/")
            if not dest_parent or not dest_parent.is_dir:
                return "", f"cp: cannot create regular file '{args[1]}': No such file or directory\n", 1
            fname = dest_p.split("/")[-1]
            dest_parent.children[fname] = VNode(fname, is_dir=src_node.is_dir, content=src_node.content, owner="student")
            return "", "", 0

        # 10. MV
        if cmd == "mv":
            if len(args) < 2:
                return "", "mv: missing file operand\n", 1
            src_p = self._resolve_path(args[0])
            dest_p = self._resolve_path(args[1])
            src_node = self._get_node(src_p)
            if not src_node:
                return "", f"mv: cannot stat '{args[0]}': No such file or directory\n", 1
            src_parent_p = "/" + "/".join([x for x in src_p.strip("/").split("/")[:-1] if x])
            src_parent = self._get_node(src_parent_p or "/")
            dest_parent_p = "/" + "/".join([x for x in dest_p.strip("/").split("/")[:-1] if x])
            dest_parent = self._get_node(dest_parent_p or "/")
            if not dest_parent or not dest_parent.is_dir:
                return "", f"mv: cannot move to '{args[1]}': No such file or directory\n", 1
            fname = dest_p.split("/")[-1]
            dest_parent.children[fname] = src_node
            src_node.name = fname
            if src_parent and src_p.split("/")[-1] in src_parent.children:
                del src_parent.children[src_p.split("/")[-1]]
            return "", "", 0

        # 11. HEAD & TAIL
        if cmd in ["head", "tail"]:
            count = 10
            filenames = []
            i = 0
            while i < len(args):
                if args[i] == "-n" and i + 1 < len(args):
                    try:
                        count = int(args[i + 1])
                    except ValueError:
                        pass
                    i += 2
                elif args[i].startswith("-") and args[i][1:].isdigit():
                    count = int(args[i][1:])
                    i += 1
                else:
                    filenames.append(args[i])
                    i += 1

            text = ""
            if filenames:
                p = self._resolve_path(filenames[0])
                n = self._get_node(p)
                if not n or n.is_dir:
                    return "", f"{cmd}: cannot open '{filenames[0]}'\n", 1
                text = n.content
            elif stdin:
                text = stdin
            else:
                return "", "", 0

            lines = text.splitlines(keepends=True)
            res_lines = lines[:count] if cmd == "head" else lines[-count:]
            return "".join(res_lines), "", 0

        # 12. WC
        if cmd == "wc":
            text = ""
            label = ""
            if args and not args[0].startswith("-"):
                p = self._resolve_path(args[0])
                n = self._get_node(p)
                if not n or n.is_dir:
                    return "", f"wc: {args[0]}: No such file\n", 1
                text = n.content
                label = f" {args[0]}"
            elif stdin:
                text = stdin

            lines_cnt = len(text.splitlines())
            words_cnt = len(text.split())
            bytes_cnt = len(text.encode("utf-8"))
            return f" {lines_cnt:>6} {words_cnt:>6} {bytes_cnt:>6}{label}\n", "", 0

        # 13. GREP
        if cmd == "grep":
            case_insensitive = "-i" in args
            invert = "-v" in args
            clean_args = [a for a in args if not a.startswith("-")]
            if not clean_args:
                return "", "grep: missing pattern\n", 2
            pattern = clean_args[0]
            targets = clean_args[1:]

            text = ""
            if targets:
                p = self._resolve_path(targets[0])
                n = self._get_node(p)
                if not n:
                    return "", f"grep: {targets[0]}: No such file or directory\n", 2
                text = n.content
            elif stdin:
                text = stdin

            matched = []
            flags = re.IGNORECASE if case_insensitive else 0
            try:
                rx = re.compile(pattern, flags)
            except re.error:
                rx = re.compile(re.escape(pattern), flags)

            for line in text.splitlines():
                is_match = bool(rx.search(line))
                if (is_match and not invert) or (not is_match and invert):
                    matched.append(line)

            return ("\n".join(matched) + ("\n" if matched else "")), "", 0 if matched else 1

        # 14. PS
        if cmd == "ps":
            c = (
                "  PID TTY          TIME CMD\n"
                "    1 ?        00:00:01 systemd\n"
                "  412 ?        00:00:00 systemd-journal\n"
                "  784 pts/0    00:00:00 bash\n"
                "  892 pts/0    00:00:00 ps\n"
            )
            if any(a in ["aux", "-ef", "-aux"] for a in args):
                c = (
                    "USER         PID %CPU %MEM    VSZ   RSS TTY      STAT START   TIME COMMAND\n"
                    "root           1  0.0  0.1 168432 12400 ?        Ss   11:00   0:01 /sbin/init\n"
                    "root         412  0.0  0.2  45120  8400 ?        S<s  11:00   0:00 /lib/systemd/systemd-journald\n"
                    "student      784  0.0  0.1  14280  5120 pts/0    Ss   11:05   0:00 /bin/bash\n"
                    "student     1024  0.0  0.0  12400  2048 pts/0    R+   11:42   0:00 ps aux\n"
                )
            return c, "", 0

        # 15. TOP
        if cmd == "top":
            c = (
                "top - 11:45:00 up 3:28, 1 user, load average: 0.08, 0.03, 0.01\n"
                "Tasks: 94 total,   1 running,  93 sleeping,   0 stopped,   0 zombie\n"
                "%Cpu(s):  2.3 us,  1.1 sy,  0.0 ni, 96.4 id,  0.2 wa,  0.0 hi,  0.0 si\n"
                "MiB Mem :   8000.0 total,   4220.1 free,   2055.2 used,   1724.7 buff/cache\n"
                "MiB Swap:   2048.0 total,   2048.0 free,      0.0 used.   5944.8 avail Mem\n\n"
                "  PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND\n"
                "  784 student   20   0   14280   5120   3100 S   0.0   0.1   0:00.12 bash\n"
                "    1 root      20   0  168432  12400   8200 S   0.0   0.2   0:01.44 systemd\n"
                "  412 root      20   0   45120   8400   6100 S   0.0   0.1   0:00.28 systemd-journal\n"
            )
            return c, "", 0

        # 16. FREE
        if cmd == "free":
            if "-m" in args:
                c = (
                    "               total        used        free      shared  buff/cache   available\n"
                    "Mem:            8000        2055        4220          45        1724        5944\n"
                    "Swap:           2048           0        2048\n"
                )
            else:
                c = (
                    "               total        used        free      shared  buff/cache   available\n"
                    "Mem:         8192000     2104320     4321456       46080     1766224     6087168\n"
                    "Swap:        2097148           0     2097148\n"
                )
            return c, "", 0

        # 17. LSCPU
        if cmd == "lscpu":
            c = (
                "Architecture:            x86_64\n"
                "  CPU op-mode(s):        32-bit, 64-bit\n"
                "  Address sizes:         39 bits physical, 48 bits virtual\n"
                "  Byte Order:            Little Endian\n"
                "CPU(s):                  4\n"
                "  On-line CPU(s) list:   0-3\n"
                "Vendor ID:               GenuineIntel\n"
                "  Model name:            OS Odyssey Virtual CPU v2.4 (x86_64)\n"
                "    CPU family:          6\n"
                "    Model:               142\n"
                "    Thread(s) per core:  1\n"
                "    Core(s) per socket:  4\n"
                "    Socket(s):           1\n"
                "Virtualization features: \n"
                "  Hypervisor vendor:     KVM\n"
                "  Virtualization type:   full\n"
                "Caches (sum of all):     \n"
                "  L1d:                   128 KiB (4 instances)\n"
                "  L1i:                   128 KiB (4 instances)\n"
                "  L2:                    1 MiB (4 instances)\n"
                "  L3:                    16 MiB (1 instance)\n"
            )
            return c, "", 0

        # 18. DF
        if cmd == "df":
            c = (
                "Filesystem     1K-blocks      Used Available Use% Mounted on\n"
                "/dev/vda1       61845248  12485600  46187648  22% /\n"
                "tmpfs             800000         0    800000   0% /dev/shm\n"
                "tmpfs             800000      1240    798760   1% /run\n"
            )
            return c, "", 0

        # 19. DU
        if cmd == "du":
            c = "4\t./projects\n16\t.\n"
            return c, "", 0

        # 20. UPTIME
        if cmd == "uptime":
            return " 11:46:12 up 3:29,  1 user,  load average: 0.05, 0.03, 0.00\n", "", 0

        # 21. UNAME
        if cmd == "uname":
            if "-a" in args:
                return "Linux os-odyssey-node01 6.5.0-generic #42-Ubuntu SMP PREEMPT_DYNAMIC x86_64 GNU/Linux\n", "", 0
            if "-r" in args:
                return "6.5.0-generic\n", "", 0
            return "Linux\n", "", 0

        # 22. WHOAMI
        if cmd == "whoami":
            return f"{self.env['USER']}\n", "", 0

        # 23. ENV
        if cmd == "env":
            return "\n".join(f"{k}={v}" for k, v in self.env.items()) + "\n", "", 0

        # 24. EXPORT
        if cmd == "export":
            for a in args:
                if "=" in a:
                    k, v = a.split("=", 1)
                    self.env[k] = v
            return "", "", 0

        # 25. HISTORY
        if cmd == "history":
            lines = [f"{i+1:>5}  {cmd_entry}" for i, cmd_entry in enumerate(self.history)]
            return "\n".join(lines) + ("\n" if lines else ""), "", 0

        # 26. CHMOD
        if cmd == "chmod":
            if len(args) < 2:
                return "", "chmod: missing operand\n", 1
            mode_arg = args[0]
            target_p = self._resolve_path(args[1])
            node = self._get_node(target_p)
            if not node:
                return "", f"chmod: cannot access '{args[1]}': No such file or directory\n", 1
            if mode_arg == "777":
                node.mode = ("d" if node.is_dir else "-") + "rwxrwxrwx"
            elif mode_arg == "755":
                node.mode = ("d" if node.is_dir else "-") + "rwxr-xr-x"
            elif mode_arg == "644":
                node.mode = ("d" if node.is_dir else "-") + "rw-r--r--"
            elif mode_arg == "+x":
                node.mode = node.mode[:3] + "x" + node.mode[4:]
            return "", "", 0

        # 27. CLEAR
        if cmd == "clear":
            return "\x1b[2J\x1b[H", "", 0

        # 28. HELP
        if cmd == "help":
            c = (
                "OS Odyssey Virtual Linux Shell - Available Commands:\n"
                "-----------------------------------------------------\n"
                "File Operations:  ls, cd, pwd, mkdir, touch, cp, mv, rm, cat, head, tail, wc, grep\n"
                "System State:     ps, top, free, lscpu, uptime, df, du, uname, whoami\n"
                "Special & /proc:  cat /proc/meminfo, cat /proc/cpuinfo, cat /proc/version\n"
                "Shell Utilities:  echo, env, export, history, clear, chmod, help\n"
                "Operators:        Pipes (|), Redirection (>, >>), Chaining (&&, ;), Variables ($VAR)\n"
            )
            return c, "", 0

        return "", f"bash: {cmd}: command not found. Type 'help' for available commands.\n", 127


# Session store
_SESSIONS: Dict[str, VirtualLinuxSession] = {}


def get_or_create_session(session_id: str) -> VirtualLinuxSession:
    if session_id not in _SESSIONS:
        _SESSIONS[session_id] = VirtualLinuxSession(session_id)
    return _SESSIONS[session_id]


def reset_session(session_id: str) -> VirtualLinuxSession:
    _SESSIONS[session_id] = VirtualLinuxSession(session_id)
    return _SESSIONS[session_id]
