import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Caption } from "./PointReveal";

// A still for checking where a caption sits on a frame from a finished reel.
export type CaptionPreviewProps = {
  readonly image: string; // file inside public/
  readonly text: string;
  readonly top: number; // vertical centre of the caption in px (1920 frame)
};

export const CaptionPreview: React.FC<CaptionPreviewProps> = ({ image, text, top }) => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    <Img src={staticFile(image)} style={{ width: 1080, height: 1920 }} />
    <Caption text={text} top={top} />
  </AbsoluteFill>
);
