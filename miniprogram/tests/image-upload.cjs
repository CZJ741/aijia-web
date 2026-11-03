const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const uploads = [];
const context = {
  module: { exports: {} },
  console,
  wx: {
    getStorageSync: () => '',
    uploadFile(options) {
      uploads.push(options.filePath);
      options.success({
        statusCode: 200,
        data: JSON.stringify({ code: 0, data: { url: `/uploads/${uploads.length}.webp` } })
      });
    }
  }
};
vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../utils/api.js'), 'utf8'), context);

async function main() {
  const localFiles = [
    'http://tmp/photo.jpg', 'https://tmp/photo.jpg',
    'http://usr/photo.jpg', 'http://store/photo.jpg',
    'wxfile://tmp/photo.jpg', '/tmp/photo.jpg'
  ];
  const remote = 'https://cdn.example.com/photo.jpg';
  const api = context.module.exports;
  const result = await api.uploadImages([...localFiles, remote]);
  assert.deepEqual(uploads, localFiles);
  assert.equal(result.length, localFiles.length + 1);
  result.slice(0, -1).forEach((url, index) => {
    assert.equal(url, `${api.BASE_URL.replace(/\/api\/?$/, '')}/uploads/${index + 1}.webp`);
  });
  assert.equal(result.at(-1), remote);

  context.wx.uploadFile = options => options.success({ statusCode: 500 });
  await assert.rejects(api.uploadImages(['http://tmp/failed.jpg']));
  console.log('Image upload regression checks passed');
}
main().catch(error => { console.error(error); process.exitCode = 1; });
