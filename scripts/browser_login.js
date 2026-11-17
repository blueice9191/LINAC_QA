async (page) => {
  const fs = require('node:fs');
  const credentials = JSON.parse(fs.readFileSync('.runtime/local-accounts.json', 'utf8'));
  await page.getByRole('textbox', {name:'Username:'}).fill('physicist');
  await page.getByRole('textbox', {name:'Password:'}).fill(credentials.physicist);
  await page.getByRole('button', {name:'Sign in', exact:true}).click();
}
