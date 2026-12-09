<template>
  <div class="privacy-page">
    <van-nav-bar
      title="相亲角用户隐私保护指引"
      left-arrow
      @click-left="$router.back()"
    />

    <div class="container">
      <div class="privacy-card">
        <div class="privacy-title">相亲角用户隐私保护指引</div>
        <div class="privacy-version">更新日期：2026-09-28</div>
        <div class="privacy-intro">
          感谢您使用相亲角。我们深知个人信息对您的重要性，并会尽全力保护您的个人信息安全可靠。本指引将向您说明我们如何收集、使用、存储和保护您的个人信息。
        </div>

        <div class="section">
          <div class="section-title">一、我们收集的信息及权限调用</div>
          <div class="section-body">
            <p>1. 账号与基础资料：您在注册或登录时提供的手机号码（用于账号登录、身份真实性核验及防止虚假欺诈）。在发布或编辑相亲启事时，您主动填写的姓名、性别、出生日期/年龄、职业、收入、体制内身份、工作城市、房产城市、身高、体重、个人简介/择偶要求及社交账号，用于生成展示相亲启事。</p>
            <p>2. 相册与图片上传权限：当您选择在启事中展示生活照片时，我们会向您申请访问设备相册或拍照权限。上传的照片仅用于启事展示，并同步接入微信内容安全检测，绝不作其他商业用途。</p>
            <p>3. 剪贴板读取与写入权限：当您点击复制启事中的联系电话或社交账号时，我们会向您申请使用剪贴板写入权限，以方便您联系对方。</p>
            <p>4. 我们不会收集您的地理位置、麦克风等无关敏感权限，不读取设备硬件识别码，不接入收集个人隐私的第三方 SDK。</p>
          </div>
        </div>

        <div class="section">
          <div class="section-title">二、信息的使用规则</div>
          <div class="section-body">
            <p>1. 婚恋匹配与展示：您的启事信息（姓名、性别、年龄、职业、收入、身高、体重、照片及个人简介）将根据平台匹配规则推荐展示给其他注册用户，这是本产品的核心基础功能。</p>
            <p>2. 联系方式保护：为保障双方隐私与防骚扰，平台对未解锁的启事联系方式默认实施脱敏保护（如 138****1234），仅在用户按平台配额主动查看时方予以解密展示。</p>
            <p>3. 内容安全审查：为营造健康干净的交友环境，您提交发布的全部文本与上传的相片将依法接入安全审查机制，严禁发布低俗涉黄、虚假诈骗及违反法律法规的信息。</p>
            <p>4. 我们承诺不会将您的个人隐私信息出售或非法共享给任何第三方机构。</p>
          </div>
        </div>

        <div class="section">
          <div class="section-title">三、信息的存储与安全保障</div>
          <div class="section-body">
            <p>1. 数据加密存储：您的个人数据保存在部署有防火墙和加密传输安全措施的专用数据库服务器中，并由专业人员维护。</p>
            <p>2. 缓存清除：部分临时状态（如登录 Token、本地草稿）存储在您手机本地缓存中，在您点击“退出登录”或“注销账号”时将立即全部清除。</p>
            <p>3. 存储期限：我们仅在实现服务目的所必需的最短期限内保留您的个人信息。当您注销账号或删除启事后，我们将对相关数据及关联服务器文件进行彻底物理删除。</p>
          </div>
        </div>

        <div class="section">
          <div class="section-title">四、您的权利（查看、修改、注销与投诉）</div>
          <div class="section-body">
            <p>1. 查询与修改权：您可以在“我的”及“我的发布”页面随时查看并修改您发布的相亲资料与照片。</p>
            <p>2. 注销账号权：您有权在“我的”页面底部随时申请注销账号。为了保护您的财产与账号安全，注销需通过本人手机短信验证码核验。注销成功后，您的所有个人档案、发布的启事、上传的照片、浏览记录将从服务器全部物理删除且不可恢复。</p>
            <p>3. 维权与屏蔽权：若您在浏览过程中发现任何违规、涉黄、诈骗、虚假或骚扰启事，您可直接在启事详情内点击“举报违规”向平台投诉，或点击“屏蔽此人”将对方加入黑名单不再接收其推荐。</p>
            <p>4. 撤回同意权：您可以通过系统设置随时撤回对相册、剪贴板等系统权限的授权。</p>
          </div>
        </div>

        <div class="section">
          <div class="section-title">五、未成年人保护</div>
          <div class="section-body">
            <p>本产品为婚恋相亲服务，仅面向年满 18 周岁的成年人。我们不会主动收集未成年人的个人信息，如您为未成年人，请停止使用本产品。</p>
          </div>
        </div>

        <div class="section">
          <div class="section-title">六、指引的更新</div>
          <div class="section-body">
            <p>我们可能适时修订本指引内容。指引更新后，我们会在产品内以公告或其他适当方式提示您。若您继续使用本产品，即表示您同意修订后的指引。</p>
          </div>
        </div>

        <div class="section">
          <div class="section-title">七、联系我们</div>
          <div class="section-body">
            <p>如您对本指引有任何疑问、意见或建议，或需要行使您的个人信息权利，请通过产品内"我的-联系客服"与我们联系，我们将在 15 个工作日内予以回复。</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
</script>

<style scoped>
.privacy-page {
  min-height: 100vh;
  background-color: var(--bg-color);
}

.container {
  padding: 10px;
}

.privacy-card {
  background-color: #fff;
  border-radius: 8px;
  padding: 16px 14px;
  margin-bottom: 10px;
}

.privacy-title {
  font-size: 17px;
  font-weight: bold;
  color: #333;
  text-align: center;
  margin-bottom: 6px;
}

.privacy-version {
  font-size: 12px;
  color: #999;
  text-align: center;
  margin-bottom: 12px;
}

.privacy-intro {
  font-size: 13px;
  color: #666;
  line-height: 1.7;
  margin-bottom: 12px;
  padding-bottom: 10px;
  border-bottom: 1px solid #f0f0f0;
}

.section {
  margin-bottom: 14px;
}

.section-title {
  font-size: 15px;
  font-weight: bold;
  color: #333;
  margin-bottom: 6px;
}

.section-body {
  display: flex;
  flex-direction: column;
}

.section-body p {
  font-size: 13px;
  color: #666;
  line-height: 1.7;
  margin: 0 0 6px 0;
  text-align: justify;
}
</style>
