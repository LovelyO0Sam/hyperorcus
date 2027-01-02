
undefined4 FUN_0e0b89ec(undefined4 param_1,int param_2,uint param_3)

{
  uint *puVar1;
  uint uVar2;
  uint uVar3;
  uint uVar4;
  uint uVar5;
  uint uVar6;
  int local_1c;
  uint uStack_18;
  
  puVar1 = DAT_0e0b8a4c;
  uStack_18 = param_3;
  for (; param_3 != 0; param_3 = param_3 - uVar6 & 0xffff) {
    uVar4 = *puVar1;
    uVar5 = puVar1[1];
    uVar2 = puVar1[3] ^ uVar5;
    uVar6 = param_3;
    if (3 < param_3) {
      uVar6 = 4;
    }
    puVar1[1] = uVar5 ^ puVar1[2] ^ uVar4;
    uVar3 = puVar1[3] + uVar4;
    local_1c = uVar4 + (uVar3 >> 0x19 | uVar3 * 0x80);
    puVar1[2] = puVar1[2] ^ uVar4 ^ uVar5 << 9;
    puVar1[3] = uVar2 >> 0x15 | uVar2 << 0xb;
    *puVar1 = uVar4 ^ uVar2;
    FUN_0e0c27fa(param_2,&local_1c,uVar6,local_1c,param_1);
    param_2 = param_2 + uVar6;
  }
  return 0;
}

