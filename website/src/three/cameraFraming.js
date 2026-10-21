export function frontCamera(width, height) {
  return [0, 2.5, Math.max(12.4, 11.2 / (width / Math.max(height, 1)))];
}
export const CAMERA_TARGET = [0, 1.95, 0];
export const ORBIT_LIMITS = { minPolarAngle: Math.PI * .4, maxPolarAngle: Math.PI * .55 };
