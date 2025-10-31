import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Login from "./pages/Login";
import SelectMode from "./pages/SelectMode";
import SelectDiff from "./pages/SelectDiff";
import PlayPvE from "./pages/PlayPvE";
import Announcement from "./pages/Announcement";
import "./App.css";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to="/login" replace />} />
        <Route path="/login" element={<Login />} />
        <Route path="/select-mode" element={<SelectMode />} />
        <Route path="/select-diff" element={<SelectDiff />} />
        <Route path="/play/:id" element={<PlayPvE />} />
        <Route path="/announcement/:id" element={<Announcement />} />
        <Route path="*" element={<div style={{padding:20}}>Not found</div>} />
      </Routes>
    </BrowserRouter>
  );
}
