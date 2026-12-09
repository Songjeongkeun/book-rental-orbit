import React, { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getUser, logout, request, setSession, getToken } from "../api.js";

const MSG_EMPTY = "찾는 책이 없습니다";
const MSG_ALREADY_BORROWED = "이미 대여 중인 책입니다";
const MSG_NOT_OWNER = "본인이 빌린 책만 반납할 수 있습니다";
const MSG_SAVE_FAILED = "저장하지 못했습니다. 다시 시도해 주세요.";

export default function BookList() {
  const navigate = useNavigate();
  const [me, setMe] = useState(getUser());
  const [items, setItems] = useState([]);
  const [query, setQuery] = useState("");
  const [appliedQuery, setAppliedQuery] = useState("");
  const [message, setMessage] = useState("");
  const [busyId, setBusyId] = useState(null);
  const [loaded, setLoaded] = useState(false);

  const load = useCallback(async (q) => {
    const path = q ? `/api/books?q=${encodeURIComponent(q)}` : "/api/books";
    try {
      const data = await request(path);
      setItems(data.items);
      setLoaded(true);
    } catch (err) {
      if (err.status !== 401) setMessage(err.message || MSG_SAVE_FAILED);
    }
  }, []);

  useEffect(() => {
    // 화면 위에 내 이름 표시: 로그인 세션의 사용자 정보를 확인한다.
    request("/api/auth/me")
      .then((user) => {
        setMe(user);
        setSession(getToken(), user);
      })
      .catch(() => {});
    load("");
  }, [load]);

  function onSearch(e) {
    e.preventDefault();
    const q = query.trim();
    setAppliedQuery(q);
    setMessage("");
    load(q);
  }

  async function act(book, action) {
    if (busyId !== null) return;
    setBusyId(book.id);
    setMessage("");
    try {
      await request(`/api/books/${book.id}/${action}`, { method: "POST" });
    } catch (err) {
      if (err.status === 409) {
        setMessage(action === "borrow" ? MSG_ALREADY_BORROWED : err.message || MSG_SAVE_FAILED);
      } else if (err.status === 403) {
        setMessage(MSG_NOT_OWNER);
      } else if (err.status !== 401) {
        setMessage(MSG_SAVE_FAILED);
      }
    } finally {
      // 성공이든 409·403 이든 목록을 새로 불러와 지금 상태를 보여 준다.
      await load(appliedQuery);
      setBusyId(null);
    }
  }

  async function onLogout() {
    await logout();
    navigate("/login", { replace: true });
  }

  return (
    <div className="page">
      <div className="topbar">
        <span className="user">{me ? me.name : ""}</span>
        <button type="button" className="secondary" onClick={onLogout}>로그아웃</button>
      </div>
      <h1>도서 목록</h1>
      <form className="toolbar" onSubmit={onSearch}>
        <input
          type="text"
          placeholder="검색어 (제목)"
          aria-label="검색어 (제목)"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <button type="submit">검색</button>
        <button type="button" onClick={() => navigate("/books/new")}>책 등록</button>
      </form>
      {message && <p className="error" role="alert">{message}</p>}
      <table>
        <thead>
          <tr>
            <th>제목</th>
            <th>저자</th>
            <th>대여 상태</th>
            <th>빌린 사람</th>
            <th>반납 예정일</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {items.map((b) => (
            <tr key={b.id}>
              <td>{b.title}</td>
              <td>{b.author || ""}</td>
              <td>{b.status}</td>
              <td>{b.status === "대여 중" ? b.borrower_name : ""}</td>
              <td>{b.status === "대여 중" ? b.due_on : ""}</td>
              <td className="actions">
                <button
                  type="button"
                  disabled={b.status !== "대여 가능" || busyId !== null}
                  onClick={() => act(b, "borrow")}
                >
                  대여
                </button>
                {b.borrowed_by_me && (
                  <button
                    type="button"
                    className="secondary"
                    disabled={busyId !== null}
                    onClick={() => act(b, "return")}
                  >
                    반납
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {loaded && items.length === 0 && appliedQuery && <p className="empty">{MSG_EMPTY}</p>}
    </div>
  );
}
