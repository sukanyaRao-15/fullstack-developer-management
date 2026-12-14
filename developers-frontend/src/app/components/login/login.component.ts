import { Component, EventEmitter, Output } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { AuthService } from '../../services/auth.service';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [FormsModule, CommonModule],
  templateUrl: './login.component.html',
  styleUrl: './login.component.css',
})
export class LoginComponent {
  email = '';
  password = '';

  errorMessage = '';
  successMessage = '';

  @Output() loginSuccess = new EventEmitter<void>();
  @Output() registerClick = new EventEmitter<void>();

  constructor(private authService: AuthService) {}

  login(): void {
    this.errorMessage = '';
    this.successMessage = '';

    this.authService.login(this.email, this.password).subscribe({
      next: () => {
        this.successMessage = 'Login successful!';
        this.loginSuccess.emit();
      },
      error: (error) => {
        if (error.status === 401) {
          this.errorMessage = 'Invalid email or password';
        } else if (error.status === 0) {
          this.errorMessage = 'Cannot connect to server';
        } else {
          const detail = error.error?.detail;

          this.errorMessage =
            typeof detail === 'string' ? detail : 'Invalid email or password';
        }
      },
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
      },
    });
  }

  goToRegister(): void {
    this.registerClick.emit();
  }
}
