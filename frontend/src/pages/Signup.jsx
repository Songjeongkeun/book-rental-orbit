import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { request } from "../api.js";

const MSG_DUPLICATE = "이미 사용 중인 아이디입니다";
const MSG_MISMATCH = "비밀번호가 서로 다릅니다";
const MSG_PASSWORD_LENGTH = "비밀번호는 8~64자여야 합니다";
const MSG_FORMAT = "입력 형식이 올바르지 않습니다";
const MSG_SAVE_FAILED = "저장하지 못했습니다. 다시 시도해 주세요.";

export default function Signup() {
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [name, setName] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function onSubmit(e) {
    e.preventDefault();
    if (busy) return;
    setError("");

    const id = username.trim().toLowerCase();
    if (!/^[a-z0-9]{4,20}$/.test(id) || name.trim().length < 1 || name.trim().length > 20) {
      setError(MSG_FORMAT + " (아이디는 영문 소문자와 숫자 4~20자, 이름은 20자 이하)");
      return;
    }
    if (password.length < 8 || password.length > 64) {
      setError(MSG_PASSWORD_LENGTH);
      return;
    }
    if (password !== confirm) {
      setError(MSG_MISMATCH);
      setPassword("");
      setConfirm("");
      return;
    }

    setBusy(true);
    try {
      await request("/api/auth/signup", {
        method: "POST",
        body: { username: id, password, password_confirm: confirm, name: name.trim() },
        auth: false,
      });
      navigate("/login");
    } catch (err) {
      if (err.status === 409) {
        // 입력한 이름은 유지하고 다른 아이디를 입력하게 한다.
        setError(MSG_DUPLICATE);
      } else if (err.status === 422 && err.message === MSG_MISMATCH) {
        setError(MSG_MISMATCH);
        setPassword("");
        setConfirm("");
      } else {
        setError(err.message || MSG_SAVE_FAILED);
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="card" onSubmit={onSubmit}>
      <h1>회원가입</h1>
      {error && <p className="error" role="alert">{error}</p>}
      <label>
        아이디
        <input
          type="text"
          value={username}
          autoComplete="username"
          onChange={(e) => setUsername(e.target.value)}
        />
      </label>
      <label>
        비밀번호
        <input
          type="password"
          value={password}
          autoComplete="new-password"
          onChange={(e) => setPassword(e.target.value)}
        />
      </label>
      <label>
        비밀번호 확인
        <input
          type="password"
          value={confirm}
          autoComplete="new-password"
          onChange={(e) => setConfirm(e.target.value)}
        />
      </label>
      <label>
        이름
        <input type="text" value={name} onChange={(e) => setName(e.target.value)} />
      </label>
      <button type="submit" disabled={busy}>가입</button>
      <div className="links">
        <Link to="/login">로그인</Link>
      </div>
    </form>
  );
}
