"use client";

import Navbar from "@/components/Navbar";

export default function SettingsPage() {
  return (
    <div>
      <Navbar />
      <main className="flex flex-col items-center justify-center min-h-screen py-16 px-4">
        <h1 className="text-4xl md:text-5xl font-extrabold mb-4 text-blue-800 dark:text-blue-200">
          Settings
        </h1>
        <p className="text-lg text-slate-700 dark:text-slate-300 max-w-xl text-center">
          This is a placeholder page for Settings. Content will be added here soon.
        </p>
      </main>
    </div>
  );
}
