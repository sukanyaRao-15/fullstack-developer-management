import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

@Injectable({
  providedIn: 'root'
})
export class FileUploadService {

  private apiUrl = `${environment.apiUrl}/uploads/`;
  
  constructor(private http: HttpClient) {}

  uploadFile(file: File): Observable<any> {
    const formData = new FormData();

    formData.append('file', file);

    return this.http.post(this.apiUrl, formData);
  }


getUploadedFiles(): Observable<any> {
  return this.http.get(this.apiUrl);
}

downloadFile(savedFilename: string): Observable<Blob> {
  return this.http.get(
    `${this.apiUrl}download/${encodeURIComponent(savedFilename)}`,
    { responseType: 'blob' }
  );
}

}