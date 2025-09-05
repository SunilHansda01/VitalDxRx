import { Component } from '@angular/core';
import { Router } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { CommonModule } from '@angular/common';
import { saveAs } from 'file-saver';

@Component({
  standalone: true,                               // 👈 standalone
  selector: 'app-doctor-review',
  templateUrl: './doctor-review.component.html',
  styleUrls: ['./doctor-review.component.css'],
  imports: [CommonModule]                         // 👈 needed for *ngIf, *ngFor, etc.
})
export class DoctorReviewComponent {
  doctorReport: string = '';
  patientReport: string = '';

  constructor(private router: Router, private http: HttpClient) {
    const nav = this.router.getCurrentNavigation();
    const state = nav?.extras?.state as { doctorReport: string; patientReport: string };

    if (state) {
      this.doctorReport = state.doctorReport;
      this.patientReport = state.patientReport;
    } else {
      console.warn('No state passed to review');
    }
  }

  downloadPDF(text: string, title: string) {
    console.log('Download clicked');
    const formData = new FormData();
    formData.append('text', text);
    formData.append('title', title);

    this.http.post('http://localhost:8000/generate-pdf', formData, {
      responseType: 'blob'
    }).subscribe({
      next: (blob) => saveAs(blob, `${title}.pdf`),
      error: (err) => {
        console.error('Failed to download PDF:', err);
        alert('PDF download failed.');
      }
    });
  }
}
