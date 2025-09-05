import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { saveAs } from 'file-saver';
import { Observable } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class DoctorReviewService {
  private apiUrl = 'http://localhost:8000';

  constructor(private http: HttpClient) {}

  /**
   * Submit doctor/patient report to backend
   */
  submitReport(reportText: string, activeTab: string) {
    return this.http.post(`${this.apiUrl}/submit-report`, {
      reportText,
      activeTab
    });
  }

  /**
   * Request backend to generate a PDF and return as Blob
   */
  generatePDF(text: string, title: string): Observable<Blob> {
    const formData = new FormData();
    formData.append('text', text);
    formData.append('title', title);

    return this.http.post(`${this.apiUrl}/generate-pdf`, formData, {
      responseType: 'blob'
    });
  }

  /**
   * Request + auto-save PDF
   */
  downloadPDF(text: string, title: string): void {
    this.generatePDF(text, title).subscribe({
      next: (blob) => saveAs(blob, `${title}.pdf`),
      error: (err) => {
        console.error('Failed to download PDF:', err);
        alert('PDF download failed.');
      }
    });
  }
}
