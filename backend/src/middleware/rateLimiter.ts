import rateLimit from 'express-rate-limit';

// 100 requests per 15 minutes per IP
export default rateLimit({
  windowMs: 15 * 60 * 1000,
  max: 100,
  message: 'Too many requests, please try again later.',
  standardHeaders: true,
  legacyHeaders: false,
});

