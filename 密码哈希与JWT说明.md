# 密码哈希与 JWT：项目代码对照

## 先记住区别

| | 密码哈希 | JWT 令牌 |
|---|---|---|
| 用途 | 注册时保存密码的哈希值，登录时核对密码 | 登录后作为访问接口的凭证 |
| 在本项目中 | bcrypt | 使用密钥签名的 JWT（HS256） |
| 保存在哪里 | 用户表的 `password_hash` 字段 | 登录接口返回给客户端；请求时由客户端携带 |
| 能否还原 | 不应从哈希值还原密码；验证时用 bcrypt 比对 | JWT 的内容可以被解码查看；签名用于验证内容未被篡改，因此不要放密码等敏感信息 |

两者的关系：**先核对密码，核对成功后才签发 JWT**。之后访问需要登录的接口时，通常验证 JWT，不需要再次提交密码。

## 1. 哪些代码管密码？

### 密码工具：`backend/app/utils/auth.py`

- `hash_password(password)`：用 bcrypt 和随机盐生成密码哈希，返回字符串。
- `verify_password(password, stored)`：用 bcrypt 比对输入的明文密码和已保存的哈希，返回是否匹配。第二个参数应该是数据库里的哈希，不是另一个明文密码。

### 用户表：`backend/app/models.py`

`User.password_hash` 保存密码哈希，不保存原始密码。`User.token_version` 是令牌版本号，属于 JWT 失效控制，不是密码哈希。

### 注册和登录：`backend/app/services/auth_service.py`

- `register_user`：接收密码，调用 `hash_password(password)`，将结果存入 `User.password_hash`。
- `login_user`：按用户名查找用户，调用 `verify_password(password, user.password_hash)`。验证通过后，再调用 `token_pair(user)` 签发令牌。

### 请求校验和修改密码：`backend/app/api/auth.py`

- `RegisterIn` 检查密码长度和两次输入是否一致；这里做的是输入校验，不是哈希。
- `PasswordIn` 接收旧密码和新密码。
- `change_password` 的目标流程是：验证旧密码 → 哈希新密码 → 更新数据库 → 增加令牌版本号。当前实现有错误，见下方“当前代码需要注意”。

## 2. 哪些代码管 JWT？

### 令牌工具：`backend/app/utils/auth.py`

- `create_token(user_id, version, kind)`：按类型创建并签名 JWT。载荷包含用户 ID（`sub`）、令牌版本（`ver`）、类型（`kind`）、签发者（`iss`）、签发时间（`iat`）和过期时间（`exp`）。
- `decode_token(token, expected_kind)`：验证并读取令牌，检查签名、签发者、类型和必要字段；无效时抛出业务错误。
- `token_pair(user)`：调用 `create_token`，生成 `access_token` 和 `refresh_token`。

### 令牌设置：`backend/app/config.py`

- `jwt_secret_key`：JWT 签名和验证使用的密钥，不是用户密码。
- `access_token_minutes`：访问令牌的有效时间，默认 15 分钟。
- `refresh_token_days`：刷新令牌的有效时间，默认 7 天。

### 从令牌获取用户：`backend/app/dependencies.py`

- `oauth`：从请求的 `Authorization: Bearer <token>` 中获取令牌。
- `user_from_token`：调用 `decode_token`，根据 `sub` 查数据库，并检查用户状态和 `token_version`。
- `get_current_user`：要求使用 access token，通过检查后提供当前用户给接口。

### 接口：`backend/app/api/auth.py`

- `/api/auth/login`：核对密码后返回一对令牌。
- `/api/auth/refresh`：使用 refresh token 获取新的一对令牌。
- `/api/auth/me` 等受保护接口：使用 access token 获取当前用户。
- `/api/auth/logout`：增加用户的 `token_version`，使之前版本的令牌在之后的用户检查中失效。

## 3. 按流程串起来

```text
注册：明文密码 → hash_password → bcrypt 哈希 → 数据库 password_hash

登录：输入密码 + 数据库 password_hash → verify_password
                                      ↓ 验证成功
                                  token_pair → access token + refresh token

访问受保护接口：access token → decode_token → 查用户和检查版本 → 返回接口数据

刷新登录凭证：refresh token → user_from_token → token_pair → 新的一对令牌
```

## 4. 当前代码需要注意

以下是对现有代码的观察，**描述目标流程不代表这些流程目前都能正常运行**：

1. `api/auth.py` 的 `change_password` 把 `data.new_password` 当成了 `verify_password` 的第二个参数。这里应核对旧密码与 `user.password_hash`；当前写法会把新明文密码当成 bcrypt 哈希，可能报错。函数末尾还调用了从 `urllib` 导入的 `response`，与前面导入的 FastAPI `Response` 不同。
2. `utils/auth.py` 的 `create_token` 使用了未导入的 `Settings`，而文件导入的是 `settings` 实例；而且 refresh 的有效期字段叫 `refresh_token_days`，当前却传给了 `timedelta(minutes=...)`。这会影响令牌签发。
3. `dependencies.py` 中用户状态判断写成了 `user.is_active`，会将启用的用户判为无效；按当前登录逻辑应检查 `not user.is_active`。该文件还使用了但没有导入 `BusinessError`。

这些问题需要另行修复和测试；本文只说明现状，没有改动业务代码。
