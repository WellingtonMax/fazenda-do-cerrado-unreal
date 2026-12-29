from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch(args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1200,'height':900})
    err=[]
    page.on('pageerror',lambda e:err.append(str(e)))
    page.goto((root/'Fazenda_do_Cerrado_Teste.html').as_uri())
    page.wait_for_function("document.querySelector('#loading').classList.contains('hidden')")
    page.screenshot(path=str(root/'Tests/build/web_desktop.png'))
    assert page.evaluate('farm.ground.filter(g=>g.cultivated).length')==529
    page.evaluate('farm.feet=center(12,12);farm.facing=0')
    page.keyboard.press('1');page.keyboard.press(' ')
    page.wait_for_function('farm.at(12,13).tilled && !farm.swing')
    page.keyboard.press(' ')
    page.wait_for_function('farm.swing && farm.swing.tool===0')
    page.wait_for_function('!farm.swing && farm.at(12,13).tilled')
    page.evaluate('farm.feet=center(21,5);farm.facing=0')
    page.keyboard.press('2')
    for _ in range(3):
        page.keyboard.press(' ')
        page.wait_for_function("document.querySelector('#msg').textContent.includes('Árvore viva')")
        assert page.evaluate('!farm.swing && farm.at(21,6).resource===1 && farm.inv.wood===0 && !farm.passable(center(21,6))')
    page.evaluate('farm.feet=center(12,12);farm.facing=0')
    p=page.evaluate('farm.feet.x')
    page.keyboard.down('d');page.wait_for_timeout(700);page.keyboard.up('d')
    assert page.evaluate('farm.feet.x')>p+50
    page.keyboard.press('5');assert page.evaluate('farm.selected')==4
    page.evaluate('farm.feet={x:500,y:430}')
    page.keyboard.press('e');page.wait_for_timeout(1000);assert page.evaluate('farm.inside && !farm.door')
    page.keyboard.press('e');page.wait_for_timeout(1000);assert not page.evaluate('farm.inside')
    page.keyboard.press('n');assert page.evaluate('farm.day')==2
    page.get_by_role('button',name='Salvar',exact=True).click();page.keyboard.press('n')
    page.get_by_role('button',name='Carregar',exact=True).click();assert page.evaluate('farm.day')==2
    assert not err,err
    mobile=browser.new_page(viewport={'width':412,'height':915},is_mobile=True,has_touch=True,device_scale_factor=2)
    mobile.goto((root/'Fazenda_do_Cerrado_Teste.html').as_uri())
    mobile.wait_for_function("document.querySelector('#loading').classList.contains('hidden')")
    assert mobile.locator('#pad').is_visible()
    mobile.get_by_role('button',name='Regador').tap();assert mobile.evaluate('farm.selected')==4
    mobile.evaluate('farm.feet=center(21,5);farm.facing=0')
    mobile.get_by_role('button',name='Machado').tap()
    mobile.locator('[data-act="use"]').tap()
    mobile.wait_for_function("document.querySelector('#msg').textContent.includes('Árvore viva')")
    assert mobile.evaluate('!farm.swing && farm.at(21,6).resource===1 && farm.inv.wood===0')
    mobile.screenshot(path=str(root/'Tests/build/web_mobile.png'))
    assert mobile.evaluate('document.documentElement.scrollWidth<=innerWidth')
    browser.close()
    print('Chromium desktop/mobile: asset loading, movement, toolbar, door traversal, day, save/load, responsive mobile PASS')
