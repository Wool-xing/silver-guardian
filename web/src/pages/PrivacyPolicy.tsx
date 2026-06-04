import { useTranslation } from "react-i18next";

export default function PrivacyPolicy() {
  const { t } = useTranslation();
  return (
    <div className="max-w-2xl mx-auto">
      <h2 className="text-2xl font-bold text-gray-800 mb-2">{t("legal.privacyTitle")}</h2>
      <p className="text-sm text-gray-400 mb-6">最后更新日期：2026年6月4日</p>

      <Section title="1. 信息收集">
        <ul className="list-disc pl-5 space-y-1 text-sm">
          <li>账户信息：手机号码、密码（加密存储）</li>
          <li>老人信息：姓名、生日、地址、紧急联系人</li>
          <li>活动数据：步数、位置、通话记录等日常活动信息</li>
          <li>设备信息：设备型号、操作系统版本、应用版本号</li>
        </ul>
      </Section>

      <Section title="2. 信息使用">
        <ul className="list-disc pl-5 space-y-1 text-sm">
          <li>监测老人日常活动，识别异常行为</li>
          <li>提供防诈骗预警和安全守护</li>
          <li>发送用药提醒和代办任务通知</li>
          <li>改进和优化我们的服务质量</li>
        </ul>
      </Section>

      <Section title="3. 数据存储与安全">
        <ul className="list-disc pl-5 space-y-1 text-sm">
          <li>数据存储于中国大陆阿里云服务器</li>
          <li>密码使用 bcrypt 加密存储</li>
          <li>采用行业标准安全措施保护数据</li>
        </ul>
      </Section>

      <Section title="4. 数据共享">
        <p className="text-sm text-gray-600">我们不会出售您的个人数据。仅在获得您明确授权、法律法规要求或与受保密协议约束的服务提供商共享时才会分享数据。</p>
      </Section>

      <Section title="5. 数据删除">
        <p className="text-sm text-gray-600">您可以随时删除账户和所有关联数据。删除后所有信息将被永久清除。</p>
      </Section>

      <Section title="6. 联系我们">
        <p className="text-sm text-gray-600">邮箱：privacy@silver-guardian.app</p>
      </Section>
    </div>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="mb-6">
      <h3 className="text-base font-semibold text-gray-700 mb-2">{title}</h3>
      {children}
    </div>
  );
}
