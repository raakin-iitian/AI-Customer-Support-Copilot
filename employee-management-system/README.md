# Employee Management System

A React + Node.js + Express + MySQL full-stack application for employee records, attendance and payroll management.

## Features
- Employee CRUD REST API
- JWT-based login and role-based authorization (Admin, HR, Staff)
- Password hashing with bcrypt
- MySQL persistence using parameterized queries
- React dashboard starter for viewing and managing employees
- Attendance and payroll schema included

## Stack
React, Node.js, Express.js, MySQL, JWT, bcrypt.

## Setup
1. Create a MySQL database and run `database/schema.sql`.
2. In `backend`, install dependencies: `npm install`.
3. Copy `.env.example` to `.env` and configure database credentials and a long random JWT secret.
4. Start backend: `npm run dev`.
5. In `frontend`, install dependencies and start the React app: `npm install && npm run dev`.

Backend defaults to port 5000. Frontend defaults to Vite port 5173.

## API
- `POST /api/auth/register` — create an account (registration is restricted to Admin role by default; initial admin should be created securely in the database).
- `POST /api/auth/login` — obtain a JWT.
- `GET /api/employees` — list employees (authenticated).
- `POST /api/employees` — create employee (Admin/HR).
- `PUT /api/employees/:id` — update employee (Admin/HR).
- `DELETE /api/employees/:id` — delete employee (Admin only).

## Security notes
This is a starter implementation. Use HTTPS in deployment, keep secrets out of Git, validate and authorize every operation, add rate limiting and audit logging before production, and never commit real employee or payroll data. Payroll and attendance tables are provided as database foundations; build and test the corresponding workflows before claiming those features are complete.
