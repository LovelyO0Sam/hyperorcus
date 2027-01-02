
void FUN_0e07680c(int param_1,uint param_2,undefined4 param_3)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  uint local_1c;
  undefined4 uStack_18;
  
  local_1c = param_2;
  uStack_18 = param_3;
  iVar1 = (*(code *)**(undefined4 **)(DAT_0e076848 + 8))
                    (DAT_0e076848,param_1,param_2 & 0xffff,
                     (code *)**(undefined4 **)(DAT_0e076848 + 8),param_1);
  if (iVar1 < 0) {
    for (uVar2 = 0; uVar2 < param_2; uVar2 = uVar2 + uVar3) {
      uVar3 = param_2 - uVar2;
      if (3 < uVar3) {
        uVar3 = 4;
      }
      local_1c = FUN_0e084e02();
      FUN_0e0885fc(param_1 + uVar2,&local_1c,uVar3);
    }
  }
  return;
}

