async (page) => {
  await page.getByRole('spinbutton',{name:'Temperature (°C)',exact:true}).fill('19.8');
  await page.getByRole('spinbutton',{name:'Pressure (mmHg)',exact:true}).fill('758.5');
  const readings = {'6X':'1.09265','6X FFF':'1.04105','10X':'1.22845','10X FFF':'1.1816',
    '6 MeV':'1.4289','9 MeV':'1.7766','12 MeV':'1.785','15 MeV':'1.80465'};
  for (const [energy,value] of Object.entries(readings)) {
    await page.getByRole('spinbutton',{name:energy+' reading 1',exact:true}).fill(value);
  }
  await page.getByRole('checkbox',{name:'Section complete',exact:true}).check();
  await page.getByRole('button',{name:'Save section',exact:true}).click();
  await page.getByRole('heading',{name:'E. Output · baseline comparison',exact:true}).waitFor();
  await page.screenshot({path:'output/playwright/monthly-output-desktop.png',fullPage:true});
}
