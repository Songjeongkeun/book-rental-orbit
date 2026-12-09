import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { request } from "../api.js";

const MSG_TITLE_REQUIRED = "제목을 입력해 주세요";
const MSG_SAVE_FAILED = "저장하지 못했습니다. 다시 시도해 주세요.";

export default function BookForm() {
  const navigate = useNavigate();
  const [title, setTitle] = useState("");
  const [author, setAuthor] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function onSubmit(e) {
    e.preventDefault();
    if (busy) return;
    setError("");
    if (title.trim() === "") {
      // 제목이 비면 등록하지 않고, 입력한 저자는 유지한다.
      setError(MSG_TITLE_REQUIRED);
      return;
    }
    setBusy(true);
    try {
      await request("/api/books", {
        method: "POST",
        body: { title: title.trim(), author: author.trim() },
      });
      navigate("/books");
    } catch (err) {
      if (err.status === 422 && err.message) setError(err.message);
      else if (err.status !== 401) setError(MSG_SAVE_FAILED);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="card" onSubmit={onSubmit}>
      <h1>도서 등록</h1>
      {error && <p className="error" role="alert">{error}</p>}
      <label>
        제목
        <input type="text" value={title} maxLength={100} onChange={(e) => setTitle(e.target.value)} />
      </label>
      <label>
        저자
        <input type="text" value={author} maxLength={50} onChange={(e) => setAuthor(e.target.value)} />
      </label>
      <button type="submit" disabled={busy}>등록</button>
    </form>
  );
}
