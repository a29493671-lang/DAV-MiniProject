import mongoose, { Document, Schema } from 'mongoose';

export interface IDepartment extends Document {
  name: string;
  code: string;
}

const DepartmentSchema: Schema<IDepartment> = new Schema({
  name: { type: String, required: true },
  code: { type: String, required: true, unique: true },
});

export const Department = mongoose.model<IDepartment>('Department', DepartmentSchema);

