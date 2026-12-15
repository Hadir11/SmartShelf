
import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ApiService } from '../../services/api.service';
import { Detection } from '../../models';

@Component({
  selector: 'app-detection',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './detection.component.html',
  styleUrl: './detection.component.css'
})
export class DetectionComponent implements OnInit {
  detections: Detection[] = [];
  selected: Detection | null = null;
  file: File | null = null;
  preview: string | null = null;
  loading = false;
  error = '';
  constructor(public api: ApiService) {}
  ngOnInit(){ this.load(); }
  load(){ this.api.getDetections().subscribe({ next: d => { this.detections=d; if(!this.selected && d.length) this.selected=d[0]; } }); }
  onFile(ev: any){
    const f = ev.target.files?.[0];
    if(!f) return;
    this.file = f; this.error='';
    const reader = new FileReader();
    reader.onload = () => this.preview = reader.result as string;
    reader.readAsDataURL(f);
  }
  analyze(){
    if(!this.file) return;
    this.loading=true; this.error='';
    this.api.analyzeImage(this.file).subscribe({
      next: d => { this.loading=false; this.selected=d; this.file=null; this.preview=null; this.load(); },
      error: e => { this.loading=false; this.error = e?.error?.detail || "Erreur d'analyse. Vérifiez que le backend et YOLO sont installés."; }
    });
  }
  pick(d: Detection){ this.selected=d; }
}
