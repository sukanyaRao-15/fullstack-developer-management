import { Component, ElementRef, OnInit, ViewChild } from '@angular/core';
import { FileUploadService } from '../services/file-upload.service';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-file-upload',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './file-upload.component.html',
  styleUrl: './file-upload.component.css',
})
export class FileUploadComponent implements OnInit {
  selectedFile: File | null = null;
  successMessage = '';
  errorMessage = '';
  isUploading = false;
  uploadedFiles: {
     original_filename: string;
     saved_filename: string;
   }[] = [];
  @ViewChild('fileInput') fileInput!: ElementRef;

  ngOnInit(): void {
    this.loadUploadedFiles();
  }

  constructor(private fileUploadService: FileUploadService) {}

  loadUploadedFiles(): void {
    this.fileUploadService.getUploadedFiles().subscribe({
      next: (response) => {
        this.uploadedFiles = response.files;
      },
      error: (error) => {
        console.log(error);
      },
    });
  }

  downloadFile(file: {
  original_filename: string;
  saved_filename: string;
}): void {
  this.fileUploadService.downloadFile(file.saved_filename).subscribe({
    next: (blob) => {
      const url = window.URL.createObjectURL(blob);

      const link = document.createElement('a');
      link.href = url;
      link.download = file.original_filename;
      link.click();

      window.URL.revokeObjectURL(url);
    },
    error: (error) => {
      console.error('Download failed:', error);
      this.errorMessage = 'Unable to download file.';
    }
  });
}

  uploadFile() {
    if (!this.selectedFile) return;
    this.successMessage = '';
    this.errorMessage = '';
    this.isUploading = true;

    this.fileUploadService.uploadFile(this.selectedFile).subscribe({
      next: (response) => {
        this.isUploading = false;
        this.successMessage = 'File uploaded successfully!';
        this.selectedFile = null;
        this.fileInput.nativeElement.value = '';
        this.loadUploadedFiles();
      },
      error: (error) => {
        this.isUploading = false;
        console.error('File upload failed:', error.error.detail);
        this.errorMessage = error.error.detail;
      },
    });
  }

  onFileSelected(event: Event) {
    this.errorMessage = '';
    this.successMessage = '';
    const input = event.target as HTMLInputElement;
    const MAX_FILE_SIZE = 5 * 1024 * 1024;
    const allowedTypes = ['application/pdf', 'image/png', 'image/jpeg'];

    if (input.files && input.files.length > 0) {
      this.selectedFile = input.files[0];

      if (this.selectedFile.size > MAX_FILE_SIZE) {
        this.selectedFile = null;
        this.errorMessage = 'File too large. Maximum size is 5 MB';
      } else if (!allowedTypes.includes(this.selectedFile.type)) {
        this.selectedFile = null;
        this.errorMessage = 'Unsupported file type';
      } else {
        console.log('Selected file:', this.selectedFile);
      }
    }
  }
}
