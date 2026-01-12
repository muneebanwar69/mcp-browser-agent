const users = []; // This will act as an in-memory "database"

// Controller to get all users
exports.getAllUsers = (req, res) => {
  res.json(users);
};

// Controller to create a new user
exports.createUser = (req, res) => {
  const user = req.body;
  users.push(user);
  res.status(201).json(user);
};
```
