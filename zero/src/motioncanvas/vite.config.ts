import {defineConfig} from 'vite';
import motionCanvas from '@motion-canvas/vite-plugin';
import ffmpeg from '@motion-canvas/ffmpeg';
const mc = (motionCanvas as any).default ?? motionCanvas;
const ff = (ffmpeg as any).default ?? ffmpeg;
export default defineConfig({server: {fs: {allow: ['/root/zt/mc']}}, plugins: [mc({project: './project.ts'}), ff()]});
