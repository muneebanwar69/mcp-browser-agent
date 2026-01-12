const express = require('express');
const config = require('./config/config');
const logger = require('./middleware/logger');
const routes = require('./routes');

const app = express();
const PORT = config.port || 3000;

// Middleware to log requests
app.use(logger);

// Middleware to parse JSON bodies
app.use(express.json());

// Setup routes
app.use('/api', routes);

// Start the server
app.listen(PORT, () => {
  console.log(`Server is running on port ${PORT}`);
});
```
