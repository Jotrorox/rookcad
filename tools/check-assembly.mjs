#!/usr/bin/env node
// Run the actual standalone viewer geometry against KiCad's STEP output.
// Usage: node tools/check-assembly.mjs [path-to-rookcad]
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join, resolve} from 'node:path';
import {Script, runInNewContext} from 'node:vm';

const tool = resolve(process.argv[2] || './rookcad');
const sample = readFileSync(new URL('../examples/layout/signal-link.kicad_pcb', import.meta.url), 'utf8');
const root = mkdtempSync(join(tmpdir(), 'rookcad 3d '));
const near = (a,b) => assert(Math.abs(a-b) < .0001, a + ' expected ' + b);

function exportScene(name, source) {
    const input = join(root, name+'.kicad_pcb'), output = join(root, name+'.html');
    writeFileSync(input, source);
    const args = ['--board-3d', input, output];
    const r = spawnSync(tool, args, {encoding:'utf8', timeout:145000});
    assert.equal(r.status, 0, r.error?.message || r.stdout+r.stderr);
    assert.equal(readFileSync(input,'utf8'), source);
    assert(!readdirSync(root).includes(name+'.kicad_prl'));
    const html = readFileSync(output,'utf8');
    assert.equal(spawnSync(tool, args, {timeout:30000}).status, 2);
    assert.equal(readFileSync(output,'utf8'), html);
    const script = id => html.split('id="'+id+'">')[1].split('</script>')[0];
    const manifest = JSON.parse(script('manifest'));
    new Script(script('view'));
    const api = runInNewContext(script('geometry')+'\n({assembly,conflicts,size,mid})', {atob,TextDecoder});
    const scene = api.assembly(script('glb'), manifest);
    const part = ref => scene.parts.find(p => p.ref===ref);
    return {...api, scene, part, check: mm => api.conflicts(scene,mm)};
}

try {
    const real = exportScene('Signal link', sample);
    assert.equal(real.scene.parts.length, 4);
    for(const p of real.scene.parts) {
        assert.equal(p.issue, '', p.ref+' needs the KiCad 10 stock 3D libraries');
        assert.equal(p.loaded, 1);
    }
    for(const layer of ['components','board','mask','silk','copper']) {
        assert(real.scene.meshes.some(m=>m.layer===layer && m.ids.length>=3));
    }
    near(real.mid(real.part('J1'))[0],103);
    near(real.mid(real.part('J1'))[2],78.54);
    near(real.mid(real.part('J2'))[0],121);
    near(real.mid(real.part('R1'))[0],112);
    near(real.mid(real.part('R1'))[2],76);
    near(real.size(real.part('R1'))[0],2);
    near(real.size(real.part('R1'))[2],1.2);
    assert.equal(real.check(.5).length,0);
    const hits = real.check(1.5);
    assert.equal(hits.length,1);
    assert.equal(hits[0].a.ref,'R1');
    assert.equal(hits[0].b.ref,'R2');
    near(hits[0].gap,1.34);

    const collision = exportScene('Overlapping', sample.replace('(at 112 78.54)','(at 112 76.8 90)'));
    near(collision.size(collision.part('R2'))[0],1.2);
    const contacts = collision.check(0);
    assert.equal(contacts.length,1);
    near(contacts[0].gap,0);
    const rear = exportScene('Rear mount', sample.replace('(layer "F.Cu") (uuid "78c6b6d7', '(layer "B.Cu") (uuid "78c6b6d7')
        .replace('(at 112 78.54)','(at 112 76)'));
    assert(rear.part('R2').hi[1]<rear.part('R1').lo[1]);
    assert.equal(rear.check(.5).length,0);

    const missing = exportScene('Partial', sample.replace('R_0805_2012Metric.step','Missing.step')
        .replace('(attr through_hole)','(attr through_hole dnp)')
        .replace('"100R"','"</script><script>unexpected()</script>"'));
    assert.equal(missing.part('J1'),undefined);
    assert.equal(missing.part('R1').issue,'Missing model');
    assert.equal(missing.part('R1').value,'</script><script>unexpected()</script>');
    assert.equal(missing.part('R2').issue,'');
    console.log('Checked STEP alignment, 1.34 mm separation, collision, rear placement, missing models, DNP and output safety.');
} finally {
    rmSync(root,{recursive:true,force:true});
}
