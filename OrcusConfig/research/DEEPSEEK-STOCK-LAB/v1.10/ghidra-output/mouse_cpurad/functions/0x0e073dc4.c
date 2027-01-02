
void FUN_0e073dc4(int param_1,uint param_2,undefined4 param_3,undefined4 param_4)

{
  undefined1 *puVar1;
  undefined4 uVar2;
  undefined1 uVar3;
  
  FUN_0e073c98();
  puVar1 = DAT_0e073e10;
  if (param_1 == 0xf) {
    uVar3 = 0x7e;
  }
  else {
    uVar3 = 0xff;
  }
  *DAT_0e073e10 = uVar3;
  if (param_2 == 2) {
    uVar2 = 0xcc;
  }
  else if (param_2 < 3) {
    if (param_2 == 0) {
      FUN_0e076834(puVar1 + 1,0xff);
      goto LAB_0e073df0;
    }
    uVar2 = 0xf0;
  }
  else {
    if (param_2 != 0xff) goto LAB_0e073df0;
    uVar2 = 0xff;
  }
  FUN_0e0886b6(puVar1 + 1,uVar2,0xff,uVar3,param_4);
LAB_0e073df0:
  *(undefined1 **)(DAT_0e073e14 + 0xed0) = puVar1;
  return;
}

