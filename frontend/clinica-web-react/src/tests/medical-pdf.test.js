// @vitest-environment jsdom
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import api from '../services/api';
import { downloadMedicalPdf } from '../services/medicalPdf';
vi.mock('../services/api',()=>({default:{get:vi.fn()}}));
beforeEach(()=>{vi.useFakeTimers();vi.clearAllMocks();vi.stubGlobal('URL',{createObjectURL:vi.fn(()=> 'blob:qa-pdf'),revokeObjectURL:vi.fn()});vi.spyOn(HTMLAnchorElement.prototype,'click').mockImplementation(()=>{});});
afterEach(()=>{vi.clearAllTimers();vi.useRealTimers();vi.restoreAllMocks();vi.unstubAllGlobals();});
it('downloads a PDF through the authenticated client without a token in its URL',async()=>{
 api.get.mockResolvedValue({data:new Blob(['%PDF-QA'],{type:'application/pdf'})});
 await downloadMedicalPdf('/pdf/vital-signs/71',1);
 expect(api.get).toHaveBeenCalledWith('/pdf/vital-signs/71',{params:{id_atencion:1},responseType:'blob'});
 expect(HTMLAnchorElement.prototype.click).toHaveBeenCalledTimes(1);
 expect(document.querySelector('a')).toBeNull();
 vi.advanceTimersByTime(60000);expect(URL.revokeObjectURL).toHaveBeenCalledWith('blob:qa-pdf');
});
it.each([new Blob([],{type:'application/pdf'}),new Blob(['error'],{type:'application/json'})])('rejects empty files and non-PDF responses',async(blob)=>{
 api.get.mockResolvedValue({data:blob});
 await expect(downloadMedicalPdf('/pdf/vital-signs/71',1)).rejects.toThrow('Invalid PDF');
 expect(HTMLAnchorElement.prototype.click).not.toHaveBeenCalled();
});
