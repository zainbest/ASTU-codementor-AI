
import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ASTU CodeMentor AI | Learn. Practice. Progress.",
  description:
    "Your intelligent academic learning companion for Python, C++, and Data Structures & Algorithms at ASTU.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
