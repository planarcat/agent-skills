# P3C PMD 自动检查规则清单

> 来源：alibaba/p3c `p3c-pmd/src/main/resources/rulesets/` 与 `messages.xml`。共 57 条规则；以上面列出的规则名为准，可用于配置 PMD / IDE 插件的扫描范围。

优先级含义：Blocker=1（必须修复）、Critical=2（严重）、Major=3（重要）。工具的判定是「必要不充分」条件：通过扫描不等于符合手册全部条款。

## 注释规约（ali-comment）

| 规则名 | 优先级 | 规则说明 | 违例提示 |
| --- | --- | --- | --- |
| `CommentsMustBeJavadocFormatRule` | Major（重要） | 类、类属性、类方法的注释必须使用javadoc规范，使用/**内容*/格式，不得使用//xxx方式和/*xxx*/方式。 | 类【%s】必须使用javadoc形式的注释；构造方法【%s()】必须使用javadoc形式的注释；构造方法【%s(%s)】必须使用javadoc形式的注释；方法【%s】必须使用javadoc形式的注释；字段【%s】必须使用javadoc形式的注释；枚举【%s】必须使用javadoc形式的注释 |
| `AbstractMethodOrInterfaceMethodMustUseJavadocRule` | Major（重要） | 所有的抽象方法（包括接口中的方法）必须要用javadoc注释、除了返回值、参数、异常说明外，还必须指出该方法做什么事情，实现什么功能。 | 抽象方法【%s】必须使用javadoc注释；接口方法【%s】必须使用javadoc注释；请详细描述方法【%s】的功能与意图；方法【%s】的参数【%s】缺少javadoc注释；方法【%s】的返回值缺少javadoc注释；方法【%s】的异常【%s】缺少javadoc注释 |
| `ClassMustHaveAuthorRule` | Major（重要） | 所有的类都必须添加创建者信息。 | 【%s】缺少包含@author的注释信息；【%s】注释缺少@author信息 |
| `EnumConstantsMustHaveCommentRule` | Critical（严重） | 所有的枚举类型字段必须要有注释，说明每个数据项的用途。 | 枚举【%s】的字段缺少注释信息 |
| `AvoidCommentBehindStatementRule` | Major（重要） | 方法内部单行注释，在被注释语句上方另起一行，使用//注释。方法内部多行注释使用/* */注释。注意与代码对齐。 | 请不要使用行尾注释 |
| `RemoveCommentedCodeRule` | Major（重要） | 及时清理不再使用的代码段或配置信息。 |  |

## 并发处理（ali-concurrent）

| 规则名 | 优先级 | 规则说明 | 违例提示 |
| --- | --- | --- | --- |
| `ThreadPoolCreationRule` | Blocker（阻断） | 线程池不允许使用Executors去创建，而是通过ThreadPoolExecutor的方式，这样的处理方式让写的同学更加明确线程池的运行规则，规避资源耗尽的风险。 | 手动创建线程池，效果会更好哦。 |
| `AvoidUseTimerRule` | Blocker（阻断） | 多线程并行处理定时任务时，Timer运行多个TimeTask时，只要其中之一没有捕获抛出的异常，其它任务便会自动终止运行，使用ScheduledExecutorService则没有这个问题。 | 使用ScheduledExecutorService代替Timer吧 |
| `AvoidManuallyCreateThreadRule` | Critical（严重） | 线程资源必须通过线程池提供，不允许在应用中自行显式创建线程。 | 不要显式创建线程，请使用线程池。 |
| `ThreadShouldSetNameRule` | Critical（严重） | 创建线程或线程池时请指定有意义的线程名称，方便出错时回溯。创建线程池的时候请使用带ThreadFactory的构造函数，并且提供自定义ThreadFactory实现或者使用第三方实现。 | 要使用带有ThreadFactory参数的ThreadPoolExecutor构造方法哦，这样你就可以方便的设置线程名字啦。；要使用带有ThreadFactory参数的ScheduledThreadPoolExecutor构造方法哦，这样你就可以方便的设置线程名字啦。 |
| `AvoidCallStaticSimpleDateFormatRule` | Critical（严重） | SimpleDateFormat 是线程不安全的类，一般不要定义为static变量，如果定义为static，必须加锁，或者使用DateUtils工具类。 | 【%s()】可能导致线程安全问题 |
| `ThreadLocalShouldRemoveRule` | Critical（严重） | 必须回收自定义的ThreadLocal变量，尤其在线程池场景下，线程经常会被复用，如果不清理自定义的 ThreadLocal变量，可能会影响后续业务逻辑和造成内存泄露等问题。尽量在代理中使用try-finally块进行回收。 | ThreadLocal字段【%s】应该至少调用一次remove()方法。 |
| `AvoidConcurrentCompetitionRandomRule` | Major（重要） | 避免Random实例被多线程使用，虽然共享该实例是线程安全的，但会因竞争同一seed 导致的性能下降。说明：Random实例包括java.util.Random 的实例或者 Math.random()的方式。 | 【Math.random()】应避免在多线程并发环境下使用。；不要在多线程并发环境下使用同一个Random对象【%s】。 |
| `CountDownShouldInFinallyRule` | Major（重要） | 使用CountDownLatch进行异步转同步操作，每个线程退出前必须调用countDown方法，线程执行代码注意catch异常，确保countDown方法可以执行，避免主线程无法执行至await方法，直到超时才返回结果。 | 【%s()】应该在finally块中调用。 |
| `LockShouldWithTryFinallyRule` | Blocker（阻断） | 在使用阻塞等待获取锁的方式中，必须在try代码块之外，并且在加锁方法与try代码块之间没有任何可能抛出异常的方法调用，避免加锁成功后，在finally中无法解锁。 说明一：如果在lock方法与try代码块之间的方法调用抛出异常，那么无法解锁，造成其它线程无法成功获取锁。 说明二：如果lock方法在try代码块之内，可能由于其它方法抛出异常，导致在finally代码块中，unlock对未加锁的对象解锁，它会调用AQS的tryRelease方法（取决于具体实现类），抛出IllegalMonitorStateException异常。 说明三：在Lock对象的lock方法实现中可能抛出unchecked异常，产生的后果与说明二相同。 | 锁【%s】必须紧跟try代码块，且unlock要放到finally第一行。 |

## 常量定义（ali-constant）

| 规则名 | 优先级 | 规则说明 | 违例提示 |
| --- | --- | --- | --- |
| `UpperEllRule` | Blocker（阻断） | long或者Long初始赋值时，必须使用大写的L，不能是小写的l，小写容易跟数字1混淆，造成误解。 | 【%s】应使用大写L |
| `UndefineMagicConstantRule` | Major（重要） | 不允许任何魔法值（即未经定义的常量）直接出现在代码中。 | 魔法值【%s】 |

## 异常处理（ali-exception）

| 规则名 | 优先级 | 规则说明 | 违例提示 |
| --- | --- | --- | --- |
| `MethodReturnWrapperTypeRule` | Major（重要） | 返回类型为基本数据类型，return包装数据类型的对象时，自动拆箱有可能产生NPE | 返回类型为基本数据类型【%s】，return包装数据类型的对象【%s】时，自动拆箱有可能产生NPE |
| `AvoidReturnInFinallyRule` | Critical（严重） | 不能在finally块中使用return，finally块中的return返回后方法结束执行，不会再执行try块中的return语句。 | 请不要在finally中使用return |
| `TransactionMustHaveRollbackRule` | Major（重要） | 事务场景中，抛出异常被catch后，如果需要回滚，一定要手动回滚事务。 | 注解【Transactional】需要设置rollbackFor属性。；方法【%s】需要在Transactional注解指定rollbackFor或者在方法中显式的rollback。 |

## 控制语句（ali-flowcontrol）

| 规则名 | 优先级 | 规则说明 | 违例提示 |
| --- | --- | --- | --- |
| `SwitchStatementRule` | Critical（严重） | 在一个switch块内，每个case要么通过break/return等来终止，要么注释说明程序将继续执行到哪一个case为止；在一个switch块内，都必须包含一个default语句并且放在最后，即使它什么代码也没有。 |  |
| `NeedBraceRule` | Blocker（阻断） | 在if/else/for/while/do语句中必须使用大括号，即使只有一行代码，避免使用下面的形式：if (condition) statements; | %s语句缺少大括号 |
| `AvoidComplexConditionRule` | Major（重要） | 除常用方法（如getXxx/isXxx）等外，不要在条件判断中执行复杂的语句，将复杂逻辑判断的结果赋值给一个有意义的布尔变量，以提高可读性。 | 请不要在条件中使用复杂的表达式。 |
| `AvoidNegationOperatorRule` | Major（重要） | 避免采用取反逻辑运算符。 | "!"运算符不利于快速理解。 |

## 命名风格（ali-naming）

| 规则名 | 优先级 | 规则说明 | 违例提示 |
| --- | --- | --- | --- |
| `ClassNamingShouldBeCamelRule` | Major（重要） | 类名使用UpperCamelCase风格，必须遵从驼峰形式，但以下情形例外：（领域模型的相关命名）DO / BO / DTO / VO / DAO | 【%s】不符合UpperCamelCase命名风格 |
| `AbstractClassShouldStartWithAbstractNamingRule` | Critical（严重） | 抽象类命名使用Abstract或Base开头 | 抽象类【%s】命名应以Abstract或Base开头 |
| `ExceptionClassShouldEndWithExceptionRule` | Critical（严重） | 异常类命名使用Exception结尾 | 【%s】命名应以Exception结尾 |
| `TestClassShouldEndWithTestNamingRule` | Major（重要） | 测试类命名以它要测试的类的名称开始，以Test结尾 | 测试类【%s】命名应以Test结尾 |
| `LowerCamelCaseVariableNamingRule` | Critical（严重） | 方法名、参数名、成员变量、局部变量都统一使用lowerCamelCase，必须遵从驼峰形式 | 方法名【%s】不符合lowerCamelCase命名风格；变量名【%s】不符合lowerCamelCase命名风格 |
| `AvoidStartWithDollarAndUnderLineNamingRule` | Critical（严重） | 所有编程相关的命名均不能以下划线或美元符号开始 | 【%s】命名不能以_或$开始 |
| `ConstantFieldShouldBeUpperCaseRule` | Critical（严重） | 常量命名应该全部大写，单词间用下划线隔开，力求语义表达完整清楚，不要嫌名字长 | 常量【%s】命名应全部大写并以下划线分隔 |
| `ServiceOrDaoClassShouldEndWithImplRule` | Critical（严重） | 对于Service和DAO类，基于SOA的理念，暴露出来的服务一定是接口，内部的实现类用Impl的后缀与接口区别 | 类名【%s】应以Impl结尾 |
| `PackageNamingRule` | Major（重要） | 包名统一使用小写，点分隔符之间有且仅有一个自然语义的英语单词。包名统一使用单数形式，但是类名如果有复数含义，类名可以使用复数形式 | 包名【%s】应全部为小写字母和数字组成 |
| `BooleanPropertyShouldNotStartWithIsRule` | Critical（严重） | POJO类中的任何布尔类型的变量，都不要加is，否则部分框架解析会引起序列化错误 | 布尔字段【%s】不要加is前缀 |
| `ArrayNamingShouldHaveBracketRule` | Major（重要） | 中括号是数组类型的一部分，数组定义如下：String[] args | 数组变量【%s】中括号位置错误 |

## OOP 规约（ali-oop）

| 规则名 | 优先级 | 规则说明 | 违例提示 |
| --- | --- | --- | --- |
| `EqualsAvoidNullRule` | Critical（严重） | Object的equals方法容易抛空指针异常，应使用常量或确定有值的对象来调用equals。 | 【%s】应该作为equals的参数，而不是调用方 |
| `WrapperTypeEqualityRule` | Blocker（阻断） | 所有的包装类对象之间值的比较，全部使用equals方法比较。 | 应使用equals方法代替== |
| `PojoMustUsePrimitiveFieldRule` | Major（重要） | 关于基本数据类型与包装数据类型的使用标准如下： 1） 所有的POJO类属性必须使用包装数据类型。 2） RPC方法的返回值和参数必须使用包装数据类型。 3） 所有的局部变量推荐使用基本数据类型。 | 字段【%s】应使用包装类型 |
| `PojoNoDefaultValueRule` | Major（重要） | 定义DO/DTO/VO等POJO类时，不要加任何属性默认值。 | 字段【%s】不应该加默认值 |
| `PojoMustOverrideToStringRule` | Major（重要） | POJO类必须写toString方法。使用工具类source> generate toString时，如果继承了另一个POJO类，注意在前面加一下super.toString。 | 【%s】没有写toString方法；注意在前面加一下super.toString；请不要在循环体内使用"+"连接字符串 |
| `StringConcatRule` | Major（重要） | 循环体内，字符串的联接方式，使用StringBuilder的append方法进行扩展。 |  |
| `BigDecimalAvoidDoubleConstructorRule` | Major（重要） | 禁止使用构造方法BigDecimal(double)的方式把double值转化为BigDecimal对象 | 使用了new BigDecimal(double)构造函数 |

## ORM 映射（ali-orm）

| 规则名 | 优先级 | 规则说明 | 违例提示 |
| --- | --- | --- | --- |
| `IbatisMethodQueryForListRule` | Major（重要） | iBATIS自带的queryForList(String statementName,int start,int size)不推荐使用 | iBATIS自带的com.ibatis.sqlmap.client.SqlMapClient.queryForList(String statementName,int start,int size)不推荐使用 |

## 其他（ali-other）

| 规则名 | 优先级 | 规则说明 | 违例提示 |
| --- | --- | --- | --- |
| `AvoidPatternCompileInMethodRule` | Blocker（阻断） | 在使用正则表达式时，利用好其预编译功能，可以有效加快正则匹配速度。 | 变量【%s】应定义为常量或者字段 |
| `AvoidApacheBeanUtilsCopyRule` | Blocker（阻断） | 避免用Apache Beanutils进行属性的copy。 |  |
| `AvoidNewDateGetTimeRule` | Blocker（阻断） | 获取当前毫秒数：System.currentTimeMillis(); 而不是new Date().getTime(); | 请使用System.currentTimeMillis()代替new Date().getTime() |
| `AvoidMissUseOfMathRandomRule` | Major（重要） | 注意 Math.random() 这个方法返回是double类型，注意取值的范围[0,1)（能够取到零值，注意除零异常），如果想获取整数类型的随机数，不要将x放大10的若干倍然后取整，直接使用Random对象的nextInt或者nextLong方法。 |  |
| `MethodTooLongRule` | Major（重要） | 单个方法的总行数不超过80行。 | 方法【%s】的总行数不要超过80行。 |
| `UseRightCaseForDateFormatRule` | Critical（严重） | 日期格式化字符串[%s]使用错误，应注意使用小写‘y’表示当天所在的年，大写‘Y’代表week in which year。 |  |
| `AvoidDoubleOrFloatEqualCompareRule` | Critical（严重） | 浮点数之间的等值判断，基本数据类型不能用==来比较，包装数据类型不能用equals来判断。 |  |
| `UseQuietReferenceNotationRule` | Major（重要） | 后台输送给页面的变量必须加感叹号，${var}——中间加感叹号！。 | 变量【%s】使用的时候应在$后加感叹号 |

## 集合处理（ali-set）

| 规则名 | 优先级 | 规则说明 | 违例提示 |
| --- | --- | --- | --- |
| `ClassCastExceptionWithToArrayRule` | Critical（严重） | 使用集合转数组的方法，必须使用集合的toArray(T[] array)，传入的是类型完全一样的数组，大小就是list.size() | 【%s】应使用大小一致类型一致的数组参数 |
| `UnsupportedExceptionWithModifyAsListRule` | Critical（严重） | 使用工具类Arrays.asList()把数组转换成集合时，不能使用其修改集合相关的方法，它的add/remove/clear方法会抛出UnsupportedOperationException异常。 | 这里使用【%s】可能会导致UnsupportedOperationException |
| `ClassCastExceptionWithSubListToArrayListRule` | Critical（严重） | ArrayList的subList结果不可强转成ArrayList，否则会抛出ClassCastException异常。 | 【%s】的结果不可强转成ArrayList |
| `ConcurrentExceptionWithModifyOriginSubListRule` | Critical（严重） | 在subList场景中，高度注意对原列表的修改，会导致子列表的遍历、增加、删除均产生ConcurrentModificationException异常。 | 【%s】在这里可能会导致ConcurrentModificationException |
| `DontModifyInForeachCircleRule` | Blocker（阻断） | 不要在foreach循环里进行元素的remove/add操作，remove元素请使用Iterator方式。 | 不要在遍历中使用【%s】 |
| `CollectionInitShouldAssignCapacityRule` | Major（重要） | 集合初始化时，指定集合初始值大小。 | 【%s】初始化时，尽量指定初始值大小 |

