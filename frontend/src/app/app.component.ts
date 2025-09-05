import { Component } from '@angular/core';
import { RouterOutlet, RouterLink, RouterLinkActive } from '@angular/router';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-root',
  standalone: true,
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.css'],
  imports: [
    CommonModule,      
    RouterOutlet,      
    RouterLink,        
    RouterLinkActive    
  ]
})
export class AppComponent {
  title = 'VitalDxRx AI';
}
