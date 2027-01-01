import { fireEvent, render, cleanup } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { useState } from 'react';
import { FilterSelect } from '@/components/job-board';

afterEach(cleanup);

it('ignores empty form events but accepts a selected year and explicit all-years reset', () => {
  const onChange = vi.fn();
  function Form() {
    const [value, setValue] = useState('');
    return <form><FilterSelect label="All years" value={value} onChange={v=>{onChange(v);setValue(v);}} items={[{value:'2026',label:'2026'}]}/></form>;
  }
  const { container } = render(<Form/>);
  const select = container.querySelector('select');
  if (!select) throw new Error('The select form control is missing');
  onChange.mockClear();
  fireEvent.change(select,{target:{value:''}});
  expect(onChange).not.toHaveBeenCalled();
  fireEvent.change(select,{target:{value:'2026'}});
  expect(onChange).toHaveBeenLastCalledWith('2026');
  fireEvent.change(select,{target:{value:'all'}});
  expect(onChange).toHaveBeenLastCalledWith('');
});