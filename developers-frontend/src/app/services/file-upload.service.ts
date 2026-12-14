import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class FileUploadService {

  private apiUrl = 'http://127.0.0.1:8000/uploads/';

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