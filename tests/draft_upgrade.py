"""python3 tests/draft_upgrade.py OLD.apk NEW.apk — Chromium assets only."""
import mimetypes
import sys
import shutil
from zipfile import ZipFile
from playwright.sync_api import sync_playwright

url = 'https://chapyar.test/'
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
    context = browser.new_context(service_workers='block')
    context.add_init_script("localStorage.setItem('chapyar.pdfPrompt.1','1')")
    errors = []

    def open_assets(apk):
        page = context.new_page()
        page.on('pageerror', lambda error: errors.append(str(error)))

        def serve(route):
            path = route.request.url.removeprefix(url).split('?')[0]
            name = 'assets/' + (path or 'index.html')
            if name not in apk.namelist():
                return route.fulfill(status=404)
            route.fulfill(body=apk.read(name), content_type=mimetypes.guess_type(name)[0] or 'application/octet-stream')

        page.route('**/*', serve)
        page.set_default_timeout(10000)
        page.goto(url)
        print(page.evaluate("document.documentElement.dataset.release"))
        return page

    snapshot = "pages.map(p=>[p.turn,p.light,p.raw.toDataURL()])"
    with ZipFile(sys.argv[1]) as old:
        page = open_assets(old)
        page.check('#draftOn')
        page.evaluate("""()=>{
          for(const color of ['blue','red']){
            const c=canvas(240,320),g=c.getContext('2d')
            g.fillStyle=color;g.fillRect(0,0,240,320)
            g.fillStyle='white';g.font='18px sans-serif';g.fillText('رسید ۱۲۳',40,60)
            add(c,color)
          }
          pages[0].turn=1;pages[1].light=17;show()
        }""")
        page.get_by_text('پیش‌نویس روی دستگاه ذخیره شد.',exact=True).wait_for()
        expected = page.evaluate(snapshot)
        assert len(expected)==2 and expected[0][2]!=expected[1][2]
        page.close()
    with ZipFile(sys.argv[2]) as new:
        page = open_assets(new)
        page.click('#draftRestore')
        page.locator('#thumbs button').nth(1).wait_for()
        assert page.evaluate(snapshot)==expected
        assert not errors, errors
    browser.close()
