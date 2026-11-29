export function normalizeAutomation(form, collections) {
  const integer = (value, minimum, maximum) => {
    if (typeof value === 'boolean' || value == null || String(value).trim() === '') return null;
    if (typeof value === 'string' && !/^\d+$/.test(value.trim())) return null;
    const number = Number(value);
    return Number.isSafeInteger(number) && number >= minimum && number <= maximum ? number : null;
  };
  const intervalo = integer(form?.intervalo, 5, 525600);
  const max_backups = integer(form?.max_backups, 1, 50);
  if (typeof form?.activo !== 'boolean' || !intervalo || !max_backups ||
      !['completa', 'incremental', 'diferencial'].includes(form.tipo) ||
      !['json', 'csv', 'xlsx', 'pdf'].includes(form.formato) ||
      !Array.isArray(form.colecciones) || form.colecciones.some(name => typeof name !== 'string' || !collections.includes(name)) ||
      (form.activo && !form.colecciones.length)) return null;
  return {activo: form.activo, tipo: form.tipo, formato: form.formato, intervalo, max_backups,
    colecciones: [...new Set(form.colecciones)]};
}
