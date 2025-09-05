// src/app/upload/upload.component.ts
import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpClientModule } from '@angular/common/http';
import { Router } from '@angular/router';
import { FileTransferService } from '../shared/file-transfer.service';

interface FileGroup {
  test: File[];
  history: File[];
  prescriptions: File[];
}

@Component({
  standalone: true,
  selector: 'app-upload',
  templateUrl: './upload.component.html',
  styleUrls: ['./upload.component.css'],
  imports: [CommonModule, FormsModule, HttpClientModule], // ✅ HttpClientModule added
})
export class UploadComponent {
  files: FileGroup = {
    test: [],
    history: [],
    prescriptions: []
  };

  doctorReport: string = '';
  patientReport: string = '';
  prescriptionNotes: string = '';

  constructor(
    private http: HttpClient,
    private router: Router,
    private fileTransferService: FileTransferService
  ) {}

  allowDrop(event: DragEvent) {
    event.preventDefault();
  }

  onDrop(event: DragEvent, type: keyof FileGroup) {
    event.preventDefault();
    if (event.dataTransfer?.files) {
      this.addFiles(type, event.dataTransfer.files);
    }
  }

  onFileChange(event: any, type: keyof FileGroup) {
    if (event.target.files) {
      this.addFiles(type, event.target.files);
    }
  }

  addFiles(type: keyof FileGroup, fileList: FileList) {
    const filesArray = Array.from(fileList);
    this.files[type].push(...filesArray);
  }

  cancel() {
    this.files = { test: [], history: [], prescriptions: [] };
    this.doctorReport = '';
    this.patientReport = '';
    this.prescriptionNotes = '';
  }

  next() {
    console.log('Analyse and Send to Doctor button clicked');

    const formData = new FormData();
    this.files.test.forEach(file => formData.append('current_reports', file));
    this.files.history.forEach(file => formData.append('previous_reports', file));
    this.files.prescriptions.forEach(file => formData.append('previous_reports', file));

    if (this.prescriptionNotes) {
      formData.append('prescription_notes', this.prescriptionNotes);
    }

    this.http.post<any>('http://localhost:8000/analyze-reports', formData).subscribe({
      next: (res) => {
        this.doctorReport = res.doctorReport;
        this.patientReport = res.patientReport;

        // Save files to shared service
        this.fileTransferService.files = this.files;

        // Navigate to Doctor Review with state
        this.router.navigate(['/doctor-review'], {
          state: {
            doctorReport: res.doctorReport,
            patientReport: res.patientReport
          }
        });
      },
      error: (err) => {
        console.error('Error uploading files:', err);
        alert('Upload failed.');
      }
    });
  }
}
