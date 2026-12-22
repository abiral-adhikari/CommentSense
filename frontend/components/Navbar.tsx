"use client";
import Image from "next/image";
import Link from "next/link";
import React from "react";
import ProfileDropDown from "@/components/ProfileDropDown";
const Navbar = () => {
  return (
    <header className="w-full">
      <nav className="nav">
        <Link href={"/"} className="flex items-center gap-1">
          <Image
            src={"/assets/images/CommentSense.png"}
            alt="logo"
            width={50}
            height={50}
            className="rounded-full"
          />
          <p className="nav-logo">
            {" "}
            Comment<span className="text-primary">Sense</span>
          </p>
        </Link>
        <div className="flex items-center gap-5">
          {process.env.NEXT_PUBLIC_ACCOUNTS === "1" && <ProfileDropDown />}
        </div>
      </nav>
    </header>
  );
};

export default Navbar;
