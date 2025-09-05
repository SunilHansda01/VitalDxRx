import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  standalone: true,                 // 👈 standalone is correct
  selector: 'app-results',
  templateUrl: './results.component.html',
  styleUrls: ['./results.component.css'],
  imports: [CommonModule]           // 👈 needed for *ngIf, *ngFor in template
})
export class ResultsComponent {
  diagnosis = 'Hypertension (Stage 1)';
  lifestyle = 'Low-sodium diet, daily walking 30 mins';
  medications = [
    { name: 'Medication 1', dosage: '5mg', duration: '30 days' },
    { name: 'Medication 2', dosage: '10mg', duration: '15 days' }
  ];
  followUp = 'Schedule after 4 weeks';

  downloadPDF() {
    console.log('Download PDF clicked');
    // later: hook into backend/pdf service
  }

  bookAppointment() {
    console.log('Book Appointment clicked');
    // later: integrate with appointment booking flow
  }
}
