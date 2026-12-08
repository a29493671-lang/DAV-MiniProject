import mongoose, { Document, Schema } from 'mongoose';

export interface IAcademicYear extends Document {
  label: string; // e.g., "2026-2027"
  startDate: Date;
  endDate: Date;
}

const AcademicYearSchema: Schema<IAcademicYear> = new Schema({
  label: { type: String, required: true, unique: true },
  startDate: { type: Date, required: true },
  endDate: { type: Date, required: true },
});

export const AcademicYear = mongoose.model<IAcademicYear>('AcademicYear', AcademicYearSchema);

