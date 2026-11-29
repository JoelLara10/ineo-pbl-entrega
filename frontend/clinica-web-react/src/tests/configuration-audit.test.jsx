// @vitest-environment jsdom
import '@testing-library/jest-dom/vitest';
import {cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react';
import {I18nextProvider} from 'react-i18next';
import {MemoryRouter} from 'react-router-dom';
import {afterEach,beforeEach,expect,it,vi} from 'vitest';
import {createAppI18n} from '../i18n/setup';
import Automation from '../pages/config/AutomationConfigScreen';
import Users from '../pages/config/UsuariosConfigScreen';
import api from '../services/api';
import {clearClinicalCache,setClinicalCache} from '../services/clinicalCache';
vi.mock('../services/api',()=>({default:{get:vi.fn(),put:vi.fn(),post:vi.fn(),delete:vi.fn()}}));
beforeEach(()=>{vi.clearAllMocks();clearClinicalCache();});
afterEach(cleanup);
async function mount(Component){const i18n=createAppI18n({getItem:()=> 'es',setItem:()=>{}});await i18n.changeLanguage('es');return render(<I18nextProvider i18n={i18n}><MemoryRouter><Component/></MemoryRouter></I18nextProvider>);}
it('no guarda valores predeterminados si falla la consulta inicial de automatización',async()=>{
 api.get.mockRejectedValue(new Error('network')); await mount(Automation);
 const button=await screen.findByRole('button',{name:/Guardar automatización/i});
 await waitFor(()=>expect(button).toBeEnabled()); fireEvent.submit(button.closest('form'));
 expect(api.put).not.toHaveBeenCalled();
});
it('retira la lista temporal de usuarios cuando el servidor deniega el acceso',async()=>{
 setClinicalCache('medical_qa_/auth/users',{data:[{id:999,username:'qa.restricted',nombre:'Restricted',role:'admin'}]},120000);
 let reject;api.get.mockImplementation(()=>new Promise((_,r)=>{reject=r;}));await mount(Users);
 expect(await screen.findByText(/qa.restricted/)).toBeInTheDocument();
 reject({response:{status:403}});
 await waitFor(()=>expect(screen.queryByText(/qa.restricted/)).not.toBeInTheDocument());
 expect(screen.queryByPlaceholderText('Usuario')).not.toBeInTheDocument();
});
