# secure-boot

> 来源：原始 `SKILL.md`。范围：安全启动：ATF 安全启动链（2.5）与 UEFI Secure Boot（4.3）。

### 2.5 ATF 安全启动链

```
安全启动信任链 (CoT - Chain of Trust):

  Root of Trust Public Key (ROTPK)
  ├── 来源: 烧录在 eFuse/OTP 中
  ├── 哈希: 存储在 BL1 中
  └── 验证: BL2 镜像的签名

  BL2 镜像
  ├── 签名: 由 ROTPK 对应的私钥签名
  ├── 验证: BL1 使用 ROTPK 验证
  └── BL2 包含: 可信密钥证书 (Trusted Key Certificate)

  可信密钥证书 (Trusted Key Certificate)
  ├── 包含: BL31/BL32/BL33 内容证书的验证密钥
  └── 验证: 使用 ROTPK 验证

  BL31/BL32/BL33 内容证书 (Content Certificate)
  ├── 包含: 各镜像的哈希值
  └── 验证: 使用可信密钥证书中的密钥验证

  BL31/BL32/BL33 镜像
  ├── 哈希: 由内容证书中的哈希验证
  └── 验证通过 → 允许加载执行

证书生成工具:
  tools/cert_create/cert_create \
      --tb-fw-cert       # 可信启动固件证书
      --soc-fw-cert      # SOC 固件证书 (BL31)
      --tos-fw-cert      # Trusted OS 固件证书 (BL32)
      --nt-fw-cert       # Non-Trusted 固件证书 (BL33)
      --rot-key key.pem  # 根密钥
```

---

### 4.3 UEFI Secure Boot

```
UEFI Secure Boot 签名链:

  Platform Key (PK)
  ├── 来源: 平台所有者 (OEM)
  ├── 存储: PK 变量 (受保护 NVRAM)
  ├── 用途: 更新 KEK 数据库
  └── 数量: 只有 1 个

  Key Exchange Key (KEK)
  ├── 来源: 由 PK 签名
  ├── 用途: 更新 db/dbx 数据库
  └── 数量: 可以有多个

  Allowed Database (db)
  ├── 包含: 允许的签名和哈希
  ├── 格式: X.509 证书或 SHA-256 哈希
  └── 用途: 验证引导程序签名

  Forbidden Database (dbx)
  ├── 包含: 禁止的签名和哈希
  ├── 格式: X.509 证书或 SHA-256 哈希
  └── 用途: 阻止已知的不安全引导程序

  验证流程:
    1. 加载引导程序 (如 GRUB)
    2. 检查引导程序签名
       ├── 签名在 db 中 → 允许启动
       ├── 签名在 dbx 中 → 拒绝启动
       ├── 哈希在 db 中 → 允许启动
       ├── 哈希在 dbx 中 → 拒绝启动
       └── 均不匹配 → 拒绝启动
    3. 引导程序验证内核 (Shim + GRUB 验证)
```
