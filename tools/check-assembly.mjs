#!/usr/bin/env node
// Exercise the offline viewer using its embedded native triangles and a local STEP fixture.
// Usage: node tools/check-assembly.mjs [path-to-rookcad]
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join, resolve} from 'node:path';
import {Script, runInNewContext} from 'node:vm';

const tool = resolve(process.argv[2] || './rookcad');
const sample = readFileSync(new URL('../examples/layout/signal-link.kicad_pcb', import.meta.url), 'utf8');
const native = readFileSync(new URL('../examples/layout/four-layer.rookpcb', import.meta.url), 'utf8');
const controller = readFileSync(new URL('../examples/controller/f405.rookpcb', import.meta.url), 'utf8');
const root = mkdtempSync(join(tmpdir(), 'rookcad 3d '));
const near = (a,b) => assert(Math.abs(a-b) < .0001, a + ' expected ' + b);

function exportScene(name, source) {
    const input = join(root, name+(source.startsWith('ROOKPCB ') ? '.rookpcb' : '.kicad_pcb'));
    const output = join(root, name+'.html');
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
    const scene = api.assembly(script('triangles'), manifest);
    const part = ref => scene.parts.find(p => p.ref===ref);
    return {...api, scene, part, check: mm => api.conflicts(scene,mm)};
}

try {
    const stack = exportScene('Four layer', native);
    assert.equal(stack.scene.parts.length,4);
    near(stack.part('R1').lo[1],1.83);
    const f405 = exportScene('Controller', controller);
    assert.equal(f405.scene.parts.length, 35);
    for (const ref of ['J1', 'U1', 'U2', 'U3', 'Y1']) assert(f405.part(ref), 'Missing '+ref);
    assert.equal(f405.check(.5).length, 0, 'Controller has a component gap below 0.5 mm');
    const real = exportScene('Signal link', sample);
    assert.equal(real.scene.parts.length, 4);
    for(const p of real.scene.parts) {
        assert.equal(p.issue, '', p.ref+' should have a nominal package');
        assert.equal(p.loaded, 1);
    }
    for(const layer of ['components','board','mask','copper']) {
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

    const missing = exportScene('Partial', sample.replace('(attr smd)','(attr smd)(model "Missing.step")')
        .replace('(attr through_hole)','(attr through_hole dnp)')
        .replace('"100R"','"</script><script>unexpected()</script>"'));
    assert.equal(missing.part('J1'),undefined);
    assert.equal(missing.part('R1').issue,'Missing model');
    assert.equal(missing.part('R1').value,'</script><script>unexpected()</script>');
    assert.equal(missing.part('R2').issue,'');
    writeFileSync(join(root, 'test.step'), `ISO-10303-21;
HEADER;
ENDSEC;
DATA;
#1=POLY_LOOP('',(#2,#3,#4));
#2=CARTESIAN_POINT('',(0.,0.,0.));
#3=CARTESIAN_POINT('',(2.,0.,0.));
#4=CARTESIAN_POINT('',(0.,3.,1.));
ENDSEC;
END-ISO-10303-21;`);
    const linked = exportScene('Linked', sample.replace('(attr smd)',
        '(attr smd)(model "${KIPRJMOD}/test.step"(offset(xyz 0 0 2))(scale(xyz 2 1 1)))'));
    assert.equal(linked.part('R1').source,1);
    near(linked.size(linked.part('R1'))[0],4);
    near(linked.part('R1').lo[1],3.6);
    near(linked.part('R1').lo[2],73);

    // Both endpoints of the second edge are reversed in the source.
    // Respecting ORIENTED_EDGE should preserve its three distinct vertices.
    writeFileSync(join(root, 'directed.stp'), `ISO-10303-21;
DATA;
#1=EDGE_LOOP('',(#2,#3,#4));
#2=ORIENTED_EDGE('',*,*,#5,.T.);
#3=ORIENTED_EDGE('',*,*,#6,.F.);
#4=ORIENTED_EDGE('',*,*,#7,.T.);
#5=EDGE_CURVE('',#8,#9,#14,.T.);
#6=EDGE_CURVE('',#10,#9,#15,.T.);
#7=EDGE_CURVE('',#10,#8,#16,.T.);
#8=VERTEX_POINT('',#11);
#9=VERTEX_POINT('',#12);
#10=VERTEX_POINT('',#13);
#11=CARTESIAN_POINT('',(0.,0.,0.));
#12=CARTESIAN_POINT('',(3.,0.,0.));
#13=CARTESIAN_POINT('',(0.,1.,0.));
#14=LINE('',#11,#17);
#15=LINE('',#13,#18);
#16=LINE('',#13,#19);
#17=VECTOR('',#20,1.);
#18=VECTOR('',#21,1.);
#19=VECTOR('',#22,1.);
#20=DIRECTION('',(1.,0.,0.));
#21=DIRECTION('',(3.,-1.,0.));
#22=DIRECTION('',(0.,-1.,0.));
ENDSEC;
END-ISO-10303-21;`);
    const binary = Buffer.alloc(134);
    binary.write('solid');
    binary.writeUInt32LE(1,80);
    [0,0,1, 0,0,0, 3,0,0, 0,1,0].forEach((n,i)=>binary.writeFloatLE(n,84+i*4));
    writeFileSync(join(root,'binary.stl'), binary);
    const imported = exportScene('Directed and binary', sample.replaceAll('(attr smd)', '(attr smd)(model "directed.stp")')
        .replace('"directed.stp"', '"binary.stl"'));
    for (const ref of ['R1','R2']) {
        assert.equal(imported.part(ref).source,1);
        near(imported.size(imported.part(ref))[0],3);
        near(imported.size(imported.part(ref))[2],1);
    }
    console.log('Checked the 35-part controller, native four-layer board, packages, local STEP, binary STL, 1.34 mm separation, collision, rear placement, missing models, DNP and output safety.');
} finally {
    rmSync(root,{recursive:true,force:true});
}
