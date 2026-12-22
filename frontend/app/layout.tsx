/** @format */

import type { Metadata } from "next";
import "./globals.css";
import "@fortawesome/fontawesome-svg-core/styles.css";
import { config } from "@fortawesome/fontawesome-svg-core";
import AuthProvider from "../lib/context/AuthProvider";
import ReduxProvider from "@/lib/context/ReduxProvider";
import { Toaster } from "react-hot-toast";
import { CustomSpinner, ErrorModal, SucessModal } from "@/components/Modals";

config.autoAddCss = false;

export const metadata: Metadata = {
  title: "Comment Sense",
  description: "Classify English comments with recurrent neural networks.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <ReduxProvider>
          <AuthProvider>
            <main className="mx-auto max-w-10xl">
              {/* <Navbar /> */}
              {children}
              <CustomSpinner />
              <SucessModal />
              <ErrorModal />
              <Toaster />
            </main>
          </AuthProvider>
        </ReduxProvider>
      </body>
    </html>
  );
}
