import useMedicalRequests from './useMedicalRequests';
import { clearClinicalCache as clearCache } from '../services/clinicalCache';
import { adminErrorMessage } from '../utils/medicalFeedback';

export default function useConfigurationRequests(context) {
  const requests = useMedicalRequests(context);
  const report = (error, show) => {
    if (!requests.current()) return;
    const message = adminErrorMessage(error);
    if ([401, 403].includes(error?.response?.status) || error?.code === 'ERR_SESSION_CHANGED') {
      clearCache();
      requests.fail(message, true);
    } else show(message);
  };
  const run = async action => {
    if (requests.sending.current || !requests.current()) return;
    requests.sending.current = true;
    try { return await action(); }
    catch (error) { report(error, message => requests.fail(message)); }
    finally { requests.sending.current = false; }
  };
  return {...requests, run, report};
}
