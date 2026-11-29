require("dotenv").config();
const express = require("express");
const cors = require("cors");
const authRoutes = require("./routes/auth");
const employeeRoutes = require("./routes/employees");

if (!process.env.JWT_SECRET) {
  throw new Error("JWT_SECRET must be configured in the environment");
}

const app = express();
app.use(cors({ origin: process.env.FRONTEND_ORIGIN || "http://localhost:5173" }));
app.use(express.json({ limit: "100kb" }));
app.get("/api/health", (_req, res) => res.json({ status: "ok" }));
app.use("/api/auth", authRoutes);
app.use("/api/employees", employeeRoutes);

const port = Number(process.env.PORT || 5000);
app.listen(port, () => console.log("API listening on port " + port));
