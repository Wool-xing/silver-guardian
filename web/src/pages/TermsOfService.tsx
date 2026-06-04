import { useTranslation } from "react-i18next";

export default function TermsOfService() {
  const { t } = useTranslation();
  return (
    <div className="max-w-2xl mx-auto">
      <h2 className="text-2xl font-bold text-gray-800 mb-2">{t("legal.termsTitle")}</h2>
      <p className="text-sm text-gray-400 mb-6">最后更新日期：2026年6月4日</p>

      <Section title="1. 服务说明">
        <p className="text-sm text-gray-600">银发守护（Silver Guardian）是一款老年人远程守护平台，帮助子女通过 Web App 远程监测父母的日常活动、接收异常预警、代办事务和管理用药提醒。</p>
      </Section>

      <Section title="2. 用户责任">
        <ul className="list-disc pl-5 space-y-1 text-sm">
          <li>您需保证提供的信息真实准确</li>
          <li>您对自己账户下的所有活动负责</li>
          <li>不得利用本服务从事任何违法活动</li>
          <li>添加老人信息前需获得其本人或法定监护人同意</li>
        </ul>
      </Section>

      <Section title="3. 免责声明">
        <ul className="list-disc pl-5 space-y-1 text-sm">
          <li>本平台为辅助工具，不替代专业医疗或护理服务</li>
          <li>AI分析结果仅供参考，紧急情况请直接拨打120/110</li>
          <li>我们尽力确保服务连续性，但不保证100%可用</li>
        </ul>
      </Section>

      <Section title="4. 知识产权">
        <p className="text-sm text-gray-600">银发守护的名称、标识、界面设计、算法和源代码均受知识产权法律保护。</p>
      </Section>

      <Section title="5. 适用法律">
        <p className="text-sm text-gray-600">本条款受中华人民共和国法律管辖。</p>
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
