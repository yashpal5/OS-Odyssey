from backend.app.linux_lab.virtual_env import get_or_create_session, reset_session
from backend.app.api.routes.linux_lab import execute_terminal_command, reset_terminal_session, TerminalExecRequest, TerminalResetRequest


def test_virtual_terminal_execution():
    session_id = "test-session-direct"
    reset_session(session_id)

    # 1. PWD
    res = execute_terminal_command(TerminalExecRequest(session_id=session_id, command="pwd"))
    assert res.stdout.strip() == "/home/student"
    assert res.exit_code == 0

    # 2. File creation via redirection
    res = execute_terminal_command(
        TerminalExecRequest(
            session_id=session_id,
            command="echo 'Virtual Linux Engine' > /home/student/test.txt",
        )
    )
    assert res.exit_code == 0

    # 3. Cat file
    res = execute_terminal_command(
        TerminalExecRequest(
            session_id=session_id,
            command="cat /home/student/test.txt",
        )
    )
    assert "Virtual Linux Engine" in res.stdout

    # 4. Pipeline and grep
    res = execute_terminal_command(
        TerminalExecRequest(
            session_id=session_id,
            command="cat /etc/passwd | grep student",
        )
    )
    assert "student:x:1000:1000" in res.stdout
    assert res.exit_code == 0

    # 5. /proc/meminfo
    res = execute_terminal_command(
        TerminalExecRequest(
            session_id=session_id,
            command="cat /proc/meminfo | grep MemTotal",
        )
    )
    assert "MemTotal:" in res.stdout

    # 6. Reset
    reset_res = reset_terminal_session(TerminalResetRequest(session_id=session_id))
    assert reset_res.cwd == "/home/student"
