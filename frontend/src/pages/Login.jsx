import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { request, setSession } from "../api.js";

const MSG_LOGIN_FAILED = "아이디 또는 비밀번호가 맞지 않습니다";
const MSG_SAVE_FAILED = "저장하지 못했습니다. 다시 시도해 주세요.";

export default function Login() {
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function onSubmit(e) {
    e.preventDefault();
    if (busy) return;
    setBusy(true);
    setError("");
    try {
      const data = await request("/api/auth/login", {
        method: "POST",
        body: { username: username.trim(), password },
        auth: false,
      });
      setSession(data.token, data.user);
      navigate("/books");
    } catch (err) {
      // 아이디와 비밀번호 중 무엇이 틀렸는지는 알려 주지 않는다. 아이디는 유지하고 비밀번호만 비운다.
      setError(err.status === 401 ? MSG_LOGIN_FAILED : err.message || MSG_SAVE_FAILED);
      setPassword("");
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="card" onSubmit={onSubmit}>
      <h1>로그인</h1>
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
          autoComplete="current-password"
          onChange={(e) => setPassword(e.target.value)}
        />
      </label>
      <button type="submit" disabled={busy}>로그인</button>
      <div className="links">
        <Link to="/signup">회원가입</Link>
      </div>
    </form>
  );
}
