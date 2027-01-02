
void FUN_0e0b2a74(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  undefined4 extraout_r1;
  undefined2 auStack_20 [2];
  undefined2 uStack_1c;
  undefined2 uStack_1a;
  undefined1 auStack_18 [12];
  
  FUN_0e0bdaac(DAT_0e0b2ac4);
  FUN_0e0bdac8(DAT_0e0b2ac4,auStack_18,DAT_0e0b2ac8);
  FUN_0e0bb748(DAT_0e0b2acc,extraout_r1,0x61b,0);
  uVar2 = DAT_0e0b2ad4;
  uVar1 = DAT_0e0b2ad0;
  do {
    do {
      iVar3 = FUN_0e0bb424(uVar1,auStack_20,0xffffffff,0xffffffff);
    } while (iVar3 != 0);
    _uStack_1c = CONCAT22(auStack_20[0],(short)uVar2);
    FUN_0e0bdaf0(auStack_18,&uStack_1c);
  } while( true );
}

