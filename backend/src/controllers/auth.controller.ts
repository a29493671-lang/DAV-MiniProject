import { Request, Response } from 'express';
import { User } from '../models/User.model';
import { generateToken } from '../utils/jwt';
import logger from '../utils/logger';

export const register = async (req: Request, res: Response) => {
  try {
    const { name, email, password, role } = req.body;
    const existing = await User.findOne({ email });
    if (existing) {
      return res.status(400).json({ success: false, error: 'Email already in use' });
    }
    const user = await User.create({ name, email, password, role });
    const token = generateToken(user.id);
    res
      .cookie('token', token, { httpOnly: true, secure: process.env.NODE_ENV === 'production' })
      .status(201)
      .json({ success: true, data: { id: user.id, name: user.name, email: user.email, role: user.role } });
  } catch (err: any) {
    logger.error('Register error: ' + err.message);
    res.status(500).json({ success: false, error: 'Server error' });
  }
};

export const login = async (req: Request, res: Response) => {
  try {
    const { email, password } = req.body;
    const user = await User.findOne({ email });
    if (!user) {
      return res.status(401).json({ success: false, error: 'Invalid credentials' });
    }
    const isMatch = await user.comparePassword(password);
    if (!isMatch) {
      return res.status(401).json({ success: false, error: 'Invalid credentials' });
    }
    const token = generateToken(user.id);
    res
      .cookie('token', token, { httpOnly: true, secure: process.env.NODE_ENV === 'production' })
      .json({ success: true, data: { id: user.id, name: user.name, email: user.email, role: user.role } });
  } catch (err: any) {
    logger.error('Login error: ' + err.message);
    res.status(500).json({ success: false, error: 'Server error' });
  }
};

export const logout = (req: Request, res: Response) => {
  res.clearCookie('token').json({ success: true, data: 'Logged out' });
};

export const getCurrentUser = (req: Request, res: Response) => {
  // @ts-ignore
  const user = req.user;
  if (!user) {
    return res.status(401).json({ success: false, error: 'Not authenticated' });
  }
  res.json({ success: true, data: user });
};

