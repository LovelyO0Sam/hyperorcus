
void FUN_23003f60(uint param_1,int param_2,uint param_3)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  uint uVar4;
  uint uVar5;
  uint uVar6;
  undefined4 local_2c;
  undefined4 uStack_28;
  undefined4 uStack_24;
  
  uVar2 = 0;
  uVar4 = (param_3 + 4) / 5 - 1 & 0xffff;
  uVar6 = param_1;
  while( true ) {
    uVar5 = param_3;
    if (uVar2 != uVar4) {
      uVar5 = 5;
    }
    uVar3 = param_1 | (uint)(uVar2 == uVar4) << 3 | (uVar2 + 1) * 0x10;
    uStack_28 = 0;
    uStack_24 = 0;
    local_2c = uVar3 & 0xff;
    thunk_FUN_0e0885fc((int)&local_2c + 1,param_2,uVar5,uVar3,uVar6);
    iVar1 = thunk_FUN_0e074604(param_1,&local_2c,uVar5 + 1 & 0xff);
    if (iVar1 == 0) break;
    uVar2 = uVar2 + 1 & 0xff;
    param_2 = param_2 + uVar5;
    param_3 = param_3 - uVar5 & 0xffff;
    if (uVar4 < uVar2) {
      return;
    }
  }
  return;
}

