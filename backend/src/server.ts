import app from './app';
import { connectDB } from './config/database';
import { env } from './config/environment';
import logger from './utils/logger';

const startServer = async () => {
  await connectDB();
  app.listen(env.PORT, () => {
    logger.info(`Server running in ${env.NODE_ENV} mode on port ${env.PORT}`);
  });
};

startServer();

