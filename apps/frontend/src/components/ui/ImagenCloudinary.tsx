"use client";

import Image, { type ImageProps } from "next/image";

import { cargadorCloudinary } from "@/lib/cloudinary";

export function ImagenCloudinary({ alt, ...props }: Omit<ImageProps, "loader">) {
  return <Image alt={alt} loader={cargadorCloudinary} {...props} />;
}
