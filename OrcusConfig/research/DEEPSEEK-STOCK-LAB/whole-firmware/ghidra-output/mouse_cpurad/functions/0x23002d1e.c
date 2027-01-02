
void FUN_23002d1e(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  int iVar2;
  uint uVar3;
  code *pcVar4;
  uint local_1c [4];
  
  *DAT_23002d68 = param_3;
  iVar2 = DAT_23002d70;
  uVar1 = DAT_23002d6c;
  do {
    do {
      do {
        thunk_FUN_0e07d494(uVar1,local_1c,0xffffffff,0xffffffff);
      } while (local_1c[0] < 100);
      uVar3 = local_1c[0] - 100 & 0xff;
      pcVar4 = *(code **)(uVar3 * 9 + iVar2 + 5);
    } while (pcVar4 == (code *)0x0);
    (*pcVar4)(uVar3 * 9 + iVar2 + 1);
  } while( true );
}

