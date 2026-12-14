import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable, tap } from 'rxjs';
import { environment } from '../../environments/environment';


@Injectable({
  providedIn: 'root'
})
export class AuthService {


 private apiUrl = `${environment.apiUrl}/auth`;

  constructor(private http: HttpClient) {}

  register(user: any): Observable<any> {
  return this.http.post(`${this.apiUrl}/register`, user);
 }

login(email: string, password: string): Observable<any> {
  const body = {
    email: email,
    password: password
  };

  return this.http.post<any>(`${this.apiUrl}/login`, body).pipe(
    tap(response => {
      this.saveTokens(response.access_token, response.refresh_token);
    })
  );
}
saveTokens(accessToken: string, refreshToken: string){
  localStorage.setItem('access_token', accessToken);
  localStorage.setItem('refresh_token', refreshToken);
}


getCurrentUser(): Observable<any> {
  return this.http.get(`${this.apiUrl}/me`);
}


refreshToken(): Observable<any> {
  const refreshToken = localStorage.getItem('refresh_token');

  return this.http.post<any>(`${this.apiUrl}/refresh`, {
    refresh_token: refreshToken
  }).pipe(
    tap(response => {
      this.saveTokens(
        response.access_token,
        response.refresh_token
      );
    })
  );
}


}
