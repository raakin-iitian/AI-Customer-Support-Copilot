const express = require("express");
const bcrypt = require("bcryptjs");
const jwt = require("jsonwebtoken");
const { body, validationResult } = require("express-validator");
const db = require("../db");

const router = express.Router();

router.post("/login",
  body("email").isEmail().normalizeEmail(),
  body("password").isString().isLength({ min: 8, max: 128 }),
  async (req, res) => {
    const errors = validationResult(req);
    if (!errors.isEmpty()) return res.status(400).json({ errors: errors.array() });

    try {
      const [users] = await db.execute(
        "SELECT id, name, email, password_hash, role FROM users WHERE email = ?",
        [req.body.email]
      );
      if (!users.length || !(await bcrypt.compare(req.body.password, users[0].password_hash))) {
        return res.status(401).json({ message: "Invalid email or password" });
      }
      const user = users[0];
      const token = jwt.sign(
        { id: user.id, name: user.name, email: user.email, role: user.role },
        process.env.JWT_SECRET,
        { expiresIn: process.env.JWT_EXPIRES_IN || "8h" }
      );
      res.json({ token, user: { id: user.id, name: user.name, email: user.email, role: user.role } });
    } catch (error) {
      console.error(error);
      res.status(500).json({ message: "Unable to sign in" });
    }
  }
);

module.exports = router;
