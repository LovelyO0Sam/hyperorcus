
void FUN_23002644(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined4 uVar5;
  
  uVar3 = DAT_23002710;
  uVar2 = DAT_2300270c;
  uVar1 = DAT_23002708;
  do {
    iVar4 = func_0x2300000c(uVar1);
    if (iVar4 == 0) {
      iVar4 = func_0x2300000c(uVar2);
      if (iVar4 == 0) {
        iVar4 = func_0x2300000c(DAT_23002724);
        if (iVar4 != 0) {
          func_0x23000012(DAT_23002728);
          iVar4 = func_0x2300000c();
          if (1999 < iVar4) {
            if (*(code **)(DAT_2300271c + 0x20) != (code *)0x0) {
              (**(code **)(DAT_2300271c + 0x20))();
            }
            func_0x23000022(DAT_23002724,0);
            uVar5 = DAT_23002728;
            goto LAB_230026a8;
          }
        }
      }
      else {
        func_0x23000012(DAT_23002718);
        iVar4 = func_0x2300000c();
        if (1 < iVar4) {
          if (*(code **)(DAT_2300271c + 0x1c) != (code *)0x0) {
            (**(code **)(DAT_2300271c + 0x1c))();
          }
          func_0x23000022(uVar2,0);
          uVar5 = DAT_23002718;
LAB_230026a8:
          func_0x23000022(uVar5);
        }
      }
      iVar4 = func_0x2300000c(uVar3);
      if (iVar4 != 0) {
        func_0x23000012(DAT_23002720);
        iVar4 = func_0x2300000c();
        if (9 < iVar4) {
          if (*(code **)(DAT_2300271c + 0x28) != (code *)0x0) {
            (**(code **)(DAT_2300271c + 0x28))();
          }
          func_0x23000022(uVar3,0);
          uVar5 = DAT_23002720;
          goto LAB_23002672;
        }
      }
    }
    else {
      func_0x23000012(DAT_23002714);
      iVar4 = func_0x2300000c();
      if (1 < iVar4) {
        FUN_230024f0(0);
        func_0x23000022(uVar1,0);
        uVar5 = DAT_23002714;
LAB_23002672:
        func_0x23000022(uVar5);
      }
    }
    thunk_FUN_0e0bc250(0x20,0);
  } while( true );
}

