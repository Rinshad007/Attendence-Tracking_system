import api from "./api";

export async function getAttendance() {
  const response = await api.get("/attendance/");
  return response.data;
}
