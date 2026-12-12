import { Component, EventEmitter, Output } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './login.component.html',
  styleUrl: './login.component.css'
})
export class LoginComponent {
email = '';
password = '';
@Output() loginSuccess = new EventEmitter<void>();


constructor(private authService: AuthService) {}

login(): void {
  this.authService.login(this.email, this.password).subscribe({
    next: (response) => {
      console.log('Login successful!');
      console.log(response);
       this.loginSuccess.emit();
    },
    error: (error) => {
      console.log('Login failed:', error.error.detail);
    }
  });
}

refreshToken(): void {
  this.authService.refreshToken().subscribe({
    next: (response) => {
      console.log('Token refreshed successfully!');
      console.log(response);
    },
    error: (error) => {
      console.log('Refresh failed:', error.error.detail);
    }
  });
}

}
