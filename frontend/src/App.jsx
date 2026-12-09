import React, { useEffect } from "react";
import { Navigate, Route, Routes, useNavigate } from "react-router-dom";
import { getToken, setUnauthorizedHandler } from "./api.js";
import Login from "./pages/Login.jsx";
import Signup from "./pages/Signup.jsx";
import BookList from "./pages/BookList.jsx";
import BookForm from "./pages/BookForm.jsx";

// 로그인 가드: 토큰이 없으면 로그인 화면으로 이동
function RequireAuth({ children }) {
  if (!getToken()) {
    return <Navigate to="/login" replace />;
  }
  return children;
}

export default function App() {
  const navigate = useNavigate();

  // API 가 401 을 돌려주면 로그인 화면으로 이동
  useEffect(() => {
    setUnauthorizedHandler(() => navigate("/login", { replace: true }));
    return () => setUnauthorizedHandler(null);
  }, [navigate]);

  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/signup" element={<Signup />} />
      <Route
        path="/books"
        element={
          <RequireAuth>
            <BookList />
          </RequireAuth>
        }
      />
      <Route
        path="/books/new"
        element={
          <RequireAuth>
            <BookForm />
          </RequireAuth>
        }
      />
      <Route path="*" element={<Navigate to="/books" replace />} />
    </Routes>
  );
}
