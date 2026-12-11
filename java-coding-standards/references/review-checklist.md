# Java 代码评审速查清单

按下列顺序扫描。每条标注手册级别与章节，命中后记录「位置 + 条款 + 问题 + 修改建议」。完整条款见对应 `handbook-*.md`。

## 1. 命名与常量（编程规约 → 命名风格 / 常量定义）

- 【强制】标识符不以 `_` 或 `$` 开始、结束；不使用拼音与英文混合、中文命名（含代码与注释）。
- 【强制】类名 `UpperCamelCase`，DO / PO / DTO / BO / VO / UID 等例外；方法名、参数、成员变量、局部变量 `lowerCamelCase`。
- 【强制】常量全大写、下划线分隔；不允许魔法值直接出现在代码中。
- 【强制】抽象类以 `Abstract` / `Base` 开头；异常类以 `Exception` 结尾；测试类以被测类名开始、`Test` 结尾。
- 【强制】数组声明为 `String[] args`，不用 `String args[]`。
- 【强制】POJO 布尔字段不加 `is` 前缀，避免序列化时属性名被误判。
- 【强制】包名全小写、单数、单一语义单词；杜绝不规范缩写。
- 【强制】Service / DAO 暴露接口，实现类以 `Impl` 结尾。
- 【推荐】设计模式体现在命名中（`*Factory` / `*Proxy` / `*Observer`）；接口方法不加 `public` 修饰符。
- 【参考】枚举类名带 `Enum` 后缀，枚举值全大写下划线分隔。
- 【参考】分层方法命名：get / list / count / save / remove / update；模型命名 xxxDO / DTO / VO。

## 2. 代码格式（编程规约 → 代码格式）

- 【强制】4 个空格缩进，禁止 Tab 字符；注释双斜线与内容之间一个空格。
- 【强制】单行字符数不超过 120，换行遵循 4 空格缩进与断点规则。
- 【强制】`if` / `for` / `while` / `switch` / `do` 与括号之间加空格；二目、三目运算符两侧各一个空格；逗号后加空格。
- 【强制】左大括号前加空格；空代码块写作 `{}`；强制类型转换右括号后不加空格。
- 【推荐】方法参数超过一定数量时换行，保持语义分组。

## 3. OOP 与日期时间（编程规约 → OOP 规约 / 日期时间）

- 【强制】通过类名访问静态字段与静态方法，不用对象引用。
- 【强制】`equals` 用常量或确定非空对象调用；包装类等值比较不用 `==`。
- 【强制】`BigDecimal` 等值比较用 `compareTo()`，禁止用 `BigDecimal(double)` 构造。
- 【强制】序列化类新增属性不修改 `serialVersionUID`；完全不兼容时修改 `serialVersionUID`。
- 【强制】`SimpleDateFormat` 不定义为 static；如必须 static，需加锁或使用 `ThreadLocal` / `DateTimeFormatter`。
- 【推荐】单个方法总行数不超过 80 行。
- 【推荐】日期统一使用 `LocalDate` / `LocalTime` / `LocalDateTime`。

## 4. 集合处理（编程规约 → 集合处理）

- 【强制】`subList` 结果不强转成 `ArrayList`；不修改父集合以免影响子列表。
- 【强制】`Arrays.asList()` 返回的集合不能调用 `add` / `remove` / `clear`。
- 【强制】`Collections.emptyList()` / `singletonList()` 等返回不可变集合，不做写操作。
- 【强制】使用集合转数组用 `toArray(new T[0])`，不用 `toArray()` 强转。
- 【推荐】集合初始化时指定容量；避免 foreach 中修改元素。

## 5. 并发处理（编程规约 → 并发处理）

- 【强制】线程池用 `ThreadPoolExecutor` 显式创建，不用 `Executors`；线程与线程池命名有意义。
- 【强制】线程资源由线程池提供，不在应用中显式 `new Thread()`。
- 【强制】自定义 `ThreadLocal` 变量用完后 `remove()`，尤其线程池场景。
- 【强制】`SimpleDateFormat` 线程不安全；`Timer` 多任务场景改用 `ScheduledExecutorService`。
- 【推荐】锁粒度尽量小；高并发下避免用 `Random` 实例竞争，改用 `ThreadLocalRandom`。

## 6. 控制语句、注释与前后端（编程规约）

- 【强制】`switch` 每个 case 用 `break` / `return` 终止；default 放在最后。
- 【强制】方法内部单行注释另起一行用 `//`，多行用 `/* */`；行尾注释禁止。
- 【强制】类、类属性、类方法的注释使用 Javadoc `/** ... */` 格式。
- 【推荐】超过 3 层嵌套使用卫语句或抽取方法，避免深层缩进。
- 【推荐】前后端 JSON 字段命名、URL 参数与枚举值保持一致。

## 7. 异常、错误码与日志（异常日志）

- 【强制】错误码为字符串 5 位，来源位 + 4 位数字；正常返回 `00000`；错误码不直接输出给用户。
- 【强制】异常不用来做流程控制；捕获异常后必须处理，不空 catch。
- 【强制】finally 块关闭资源；不要在 finally 中使用 `return`。
- 【强制】生产环境禁止 `System.out` / `System.err` 输出，禁止 `e.printStackTrace()`。
- 【强制】日志输出用占位符 `{}`，不做字符串拼接；设置 `additivity=false` 避免重复打印。
- 【推荐】区分 unchecked / checked 异常，避免直接抛 `new RuntimeException()`。

## 8. 安全规约

- 【强制】访问敏感数据前必须鉴权；用户传入参数一律做有效性校验。
- 【强制】SQL 参数使用预编译，禁止字符串拼接；敏感数据脱敏后展示或日志输出。
- 【强制】表单提交、URL 参数做 XSS / CSRF 防护；文件上传校验类型与大小。

## 9. MySQL 与 ORM

- 【强制】表达是与否的字段用 `is_xxx` 命名，`unsigned tinyint`；POJO 中对应字段不加 `is`。
- 【强制】主键 `bigint unsigned`；索引命名 `pk_` / `uk_` / `idx_`；禁止外键与级联。
- 【强制】表查询一律不用 `*` 作为字段列表；`varchar` 长度不超过 5000。
- 【强制】分页查询先判断 count 为 0 直接返回；数据订正先 select 再执行。
- 【强制】不允许用 `HashMap` / `Hashtable` 作为查询结果集输出。
- 【推荐】利用覆盖索引避免回表；`in` 集合元素数量控制在 1000 以内。

## 10. 工程结构与设计

- 【强制】线上应用不依赖 SNAPSHOT 版本；一组二方库使用统一版本变量。
- 【强制】二方库可定义枚举作为入参，但接口返回值不允许使用枚举类型。
- 【推荐】线上 JVM 的 Xms 与 Xmx 设置相同容量。
- 【推荐】类在设计与实现时符合单一原则，避免职责过重的大类。

## 使用提示

- 「硬性阻断」只取【强制】项；【推荐】项单独列出并附理由。
- 对同一文件的多条问题，先按级别、再按行号排序。
- 脚本 `scripts/check_java_style.py` 的告警对应本清单的可正则判定部分，结果需人工复核。
