const express = require("express");
const { body, param, validationResult } = require("express-validator");
const db = require("../db");
const { authenticate, allowRoles } = require("../middleware/auth");

const router = express.Router();
router.use(authenticate);

router.get("/", async (_req, res) => {
  try {
    const [rows] = await db.execute(
      "SELECT id, employee_code, name, email, department, designation, status, created_at FROM employees ORDER BY id DESC"
    );
    res.json(rows);
  } catch (error) {
    console.error(error);
    res.status(500).json({ message: "Unable to fetch employees" });
  }
});

router.post("/",
  allowRoles("Admin", "HR"),
  body("employee_code").trim().isLength({ min: 2, max: 30 }),
  body("name").trim().isLength({ min: 2, max: 100 }),
  body("email").isEmail().normalizeEmail(),
  body("department").optional().trim().isLength({ max: 80 }),
  body("designation").optional().trim().isLength({ max: 80 }),
  async (req, res) => {
    const errors = validationResult(req);
    if (!errors.isEmpty()) return res.status(400).json({ errors: errors.array() });
    const { employee_code, name, email, department = null, designation = null } = req.body;
    try {
      const [result] = await db.execute(
        "INSERT INTO employees (employee_code, name, email, department, designation) VALUES (?, ?, ?, ?, ?)",
        [employee_code, name, email, department, designation]
      );
      res.status(201).json({ id: result.insertId, message: "Employee created" });
    } catch (error) {
      if (error.code === "ER_DUP_ENTRY") return res.status(409).json({ message: "Employee code or email already exists" });
      console.error(error);
      res.status(500).json({ message: "Unable to create employee" });
    }
  }
);

router.put("/:id",
  allowRoles("Admin", "HR"),
  param("id").isInt({ min: 1 }),
  body("name").optional().trim().isLength({ min: 2, max: 100 }),
  body("email").optional().isEmail().normalizeEmail(),
  async (req, res) => {
    const errors = validationResult(req);
    if (!errors.isEmpty()) return res.status(400).json({ errors: errors.array() });
    const allowed = ["name", "email", "department", "designation", "status"];
    const entries = Object.entries(req.body).filter(([key]) => allowed.includes(key));
    if (!entries.length) return res.status(400).json({ message: "No editable fields supplied" });
    const setClause = entries.map(([key]) => "`" + key + "` = ?").join(", ");
    try {
      const [result] = await db.execute(
        "UPDATE employees SET " + setClause + " WHERE id = ?",
        [...entries.map(([, value]) => value), req.params.id]
      );
      if (!result.affectedRows) return res.status(404).json({ message: "Employee not found" });
      res.json({ message: "Employee updated" });
    } catch (error) {
      console.error(error);
      res.status(500).json({ message: "Unable to update employee" });
    }
  }
);

router.delete("/:id", allowRoles("Admin"), param("id").isInt({ min: 1 }), async (req, res) => {
  try {
    const [result] = await db.execute("DELETE FROM employees WHERE id = ?", [req.params.id]);
    if (!result.affectedRows) return res.status(404).json({ message: "Employee not found" });
    res.json({ message: "Employee deleted" });
  } catch (error) {
    console.error(error);
    res.status(500).json({ message: "Unable to delete employee" });
  }
});

module.exports = router;
