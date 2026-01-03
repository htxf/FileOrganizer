# Windows Store Publishing Guide

To publish this application to the Microsoft Store, you cannot simply upload the `.exe` file. You must package it as an **MSIX** package.

## Prerequisites
- **Microsoft Partner Center Account**: You need to register as a developer (cost ~19 USD for individuals).
- **MSIX Packaging Tool**: Available for free from the Microsoft Store on Windows 10/11.

## Steps to Package

1.  **Prepare the Exe**:
    - Ensure `FileOrganizer.exe` works correctly.
    - It is located in the `dist` folder.

2.  **Use MSIX Packaging Tool**:
    - Open the tool and select "Application Package".
    - Choose "Create package on this computer".
    - **Installer**: Select your `FileOrganizer.exe`.
    - **Signing**: You will need a code signing certificate. For testing/sideloading, you can create a self-signed certificate. For the Store, Microsoft handles the signing after submission usually, but you still need a valid package identity.

3.  **Package Identity**:
    - If you have a Partner Center account, reserve a name for your app.
    - Use the Publisher Name and App Name provided by the Partner Center in the MSIX tool to ensure they match.

4.  **Submission**:
    - Login to [Partner Center](https://partner.microsoft.com/dashboard).
    - Create a new application submission.
    - Upload the `.msix` or `.msixbundle` file created by the tool.
    - Fill in Store Listing details (Description, Screenshots, etc.).
    - Submit for certification.
